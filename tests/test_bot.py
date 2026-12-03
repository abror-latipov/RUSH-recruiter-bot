import logging
from types import SimpleNamespace

import pytest
from telegram import Contact, User
from telegram.error import ChatMigrated, Conflict, Forbidden

import bot
import texts

RECRUITERS = -100123
CANDIDATE = User(id=42, first_name="Dilnoza", last_name="<Karimova>", is_bot=False, username="dilnoza")


# --- fakes -------------------------------------------------------------------


class FakeChat:
    def __init__(self, chat_id=42):
        self.id = chat_id
        self.sent = []

    async def send_message(self, text, reply_markup=None, parse_mode=None):
        self.sent.append(text)


class FakeBot:
    def __init__(self, failing=(), migrated=None):
        self.failing = set(failing)
        self.migrated = migrated or {}
        self.documents = []

    async def send_document(self, chat_id, document, caption, parse_mode):
        if chat_id in self.failing:
            raise Forbidden("bot is not a member of the group chat")
        if chat_id in self.migrated:
            raise ChatMigrated(self.migrated[chat_id])
        self.documents.append((chat_id, document, caption))


class FakeQuery:
    def __init__(self, data):
        self.data = data
        self.edited = []

    async def answer(self):
        pass

    async def edit_message_text(self, text):
        self.edited.append(text)


class Session:
    """One candidate talking to the bot."""

    def __init__(self, recruiter_chats=(RECRUITERS,), fake_bot=None, user=CANDIDATE):
        self.chat = FakeChat(user.id)
        self.user = user
        self.bot = fake_bot or FakeBot()
        self.context = SimpleNamespace(
            user_data={}, bot_data={"recruiter_chats": list(recruiter_chats)}, bot=self.bot
        )

    def _update(self, **message_fields):
        message = SimpleNamespace(**message_fields)
        message.reply_text = self.chat.send_message
        return SimpleNamespace(effective_chat=self.chat, effective_user=self.user, message=message)

    @property
    def last(self):
        return self.chat.sent[-1]

    async def start(self):
        await bot.start(self._update(text="/start"), self.context)

    async def pick(self, lang):
        query = FakeQuery(f"lang:{lang}")
        update = SimpleNamespace(effective_chat=self.chat, effective_user=self.user, callback_query=query)
        await bot.language_chosen(update, self.context)
        return query

    async def share_contact(self, phone="998901234567", owner_id=None):
        contact = Contact(phone_number=phone, first_name="X", user_id=owner_id or self.user.id)
        await bot.contact_received(self._update(contact=contact), self.context)

    async def type(self, text):
        await bot.text_received(self._update(text=text), self.context)

    async def send_file(self, name, file_id="FILE1"):
        document = SimpleNamespace(file_name=name, file_id=file_id)
        await bot.document_received(self._update(document=document), self.context)

    async def send_photo(self):
        await bot.wrong_media(self._update(), self.context)


# --- helpers -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("+998 90 123 45 67", "+998901234567"),
        ("998901234567", "+998901234567"),
        ("90 123-45-67", "+998901234567"),
        ("(90) 123 45 67", "+998901234567"),
        ("+7 912 345 67 89", "+79123456789"),
        ("hello", None),
        ("12345", None),
        ("", None),
    ],
)
def test_normalize_phone(raw, expected):
    assert bot.normalize_phone(raw) == expected


@pytest.mark.parametrize(
    ("name", "ok"),
    [("cv.pdf", True), ("CV.PDF", True), ("Resume.docx", True), ("cv.doc", False),
     ("cv.jpg", False), ("virus.pdf.exe", False), (None, False), ("", False)],
)
def test_allowed_files(name, ok):
    assert bot.is_allowed_file(name) is ok


def test_parse_chat_ids():
    assert bot.parse_chat_ids("") == []
    assert bot.parse_chat_ids("-1001234567890") == [-1001234567890]
    assert bot.parse_chat_ids(' "123" , -456; ') == [123, -456]
    with pytest.raises(ValueError, match="not a chat ID"):
        bot.parse_chat_ids("@my_group")


def test_both_languages_have_every_text():
    assert texts.TEXTS["uz"].keys() == texts.TEXTS["ru"].keys()
    assert all(value.strip() for lang in texts.TEXTS.values() for value in lang.values())


def test_recruiter_card_escapes_names():
    from datetime import datetime, timezone

    card = bot.recruiter_card(CANDIDATE, "+998901234567", "uz", datetime(2026, 12, 3, 18, 0, tzinfo=timezone.utc))
    assert "&lt;Karimova&gt;" in card and "<Karimova>" not in card
    assert "+998901234567" in card and "@dilnoza" in card
    assert "узбекский" in card
    assert "03.12.2026 23:00" in card  # shown in Tashkent time


def test_app_builds_with_all_handlers():
    app = bot.build_app("123456:TEST", [RECRUITERS])
    assert app.bot_data["recruiter_chats"] == [RECRUITERS]
    assert len(app.handlers[0]) == 8


# --- candidate flow ----------------------------------------------------------


async def test_happy_path_in_uzbek():
    s = Session()
    await s.start()
    assert s.last == texts.CHOOSE_LANGUAGE

    query = await s.pick("uz")
    assert query.edited == [texts.TEXTS["uz"]["language_set"]]
    assert s.last == texts.TEXTS["uz"]["ask_phone"]

    await s.share_contact("998901234567")
    assert texts.TEXTS["uz"]["phone_saved"] in s.chat.sent
    assert s.last == texts.TEXTS["uz"]["ask_cv"]

    await s.send_file("Dilnoza_CV.pdf")
    [(chat_id, file_id, caption)] = s.bot.documents
    assert (chat_id, file_id) == (RECRUITERS, "FILE1")
    assert "+998901234567" in caption
    assert s.last == texts.TEXTS["uz"]["sent"]


async def test_cv_before_phone_in_russian_is_held_then_sent():
    s = Session()
    await s.start()
    await s.pick("ru")
    await s.send_file("resume.docx")
    assert s.last == texts.TEXTS["ru"]["cv_waiting_for_phone"]
    assert s.bot.documents == []

    await s.type("90 123 45 67")
    assert len(s.bot.documents) == 1
    assert "+998901234567" in s.bot.documents[0][2]
    assert "русский" in s.bot.documents[0][2]
    assert s.last == texts.TEXTS["ru"]["sent"]


async def test_second_cv_goes_through_without_asking_again():
    s = Session()
    await s.start()
    await s.pick("uz")
    await s.share_contact()
    await s.send_file("cv.pdf", "A")
    await s.send_file("cv_v2.pdf", "B")
    assert [doc[1] for doc in s.bot.documents] == ["A", "B"]


async def test_wrong_files_and_photos_are_refused():
    s = Session()
    await s.start()
    await s.pick("uz")
    await s.share_contact()

    await s.send_file("cv.jpg")
    assert s.last == texts.TEXTS["uz"]["wrong_format"]
    await s.send_photo()
    assert s.last == texts.TEXTS["uz"]["wrong_media"]
    assert s.bot.documents == []
    assert "cv" not in s.context.user_data


async def test_someone_elses_contact_is_refused():
    s = Session()
    await s.start()
    await s.pick("ru")
    await s.share_contact(owner_id=999)
    assert s.last == texts.TEXTS["ru"]["not_your_contact"]
    assert "phone" not in s.context.user_data


async def test_random_text_just_repeats_the_next_step():
    s = Session()
    await s.start()
    await s.pick("uz")
    await s.type("salom, ishga kirmoqchiman")
    assert s.last == texts.TEXTS["uz"]["ask_phone"]
    await s.share_contact()
    await s.type("qachon javob berasiz?")
    assert s.last == texts.TEXTS["uz"]["ask_cv"]


async def test_after_a_restart_the_candidate_is_asked_again():
    s = Session()  # empty user_data, as after a redeploy
    await s.send_file("cv.pdf")
    assert s.last == texts.CHOOSE_LANGUAGE
    await s.pick("ru")
    assert s.last == texts.TEXTS["ru"]["cv_waiting_for_phone"]
    await s.share_contact()
    assert len(s.bot.documents) == 1


async def test_before_choosing_a_language_messages_are_bilingual():
    s = Session()
    await s.send_photo()
    assert texts.TEXTS["uz"]["wrong_media"] in s.last
    assert texts.TEXTS["ru"]["wrong_media"] in s.last


# --- delivery problems ---------------------------------------------------------


async def test_no_recruiter_chat_configured(caplog):
    s = Session(recruiter_chats=())
    await s.start()
    await s.pick("uz")
    await s.share_contact()
    await s.send_file("cv.pdf")
    assert s.last == texts.TEXTS["uz"]["send_failed"]
    assert "RECRUITER_CHAT_ID is not set" in caplog.text


async def test_unreachable_recruiter_chat(caplog):
    s = Session(fake_bot=FakeBot(failing={RECRUITERS}))
    await s.start()
    await s.pick("ru")
    await s.share_contact()
    await s.send_file("cv.pdf")
    assert s.last == texts.TEXTS["ru"]["send_failed"]
    assert "Is the bot a member of that chat" in caplog.text


async def test_one_of_two_chats_failing_still_counts_as_sent():
    s = Session(recruiter_chats=(RECRUITERS, -100999), fake_bot=FakeBot(failing={-100999}))
    await s.start()
    await s.pick("uz")
    await s.share_contact()
    await s.send_file("cv.pdf")
    assert s.last == texts.TEXTS["uz"]["sent"]


async def test_group_upgraded_to_supergroup_still_gets_the_cv(caplog):
    s = Session(fake_bot=FakeBot(migrated={RECRUITERS: -1009876}))
    await s.start()
    await s.pick("uz")
    await s.share_contact()
    await s.send_file("cv.pdf")
    assert s.bot.documents[0][0] == -1009876
    assert "-1009876" in caplog.text


# --- recruiter setup and errors ----------------------------------------------


async def test_chat_id_command():
    chat = FakeChat(-100555)
    update = SimpleNamespace(effective_chat=chat)
    await bot.show_chat_id(update, SimpleNamespace(bot_data={"recruiter_chats": []}))
    assert "-100555" in chat.sent[0] and "RECRUITER_CHAT_ID" in chat.sent[0]

    await bot.show_chat_id(update, SimpleNamespace(bot_data={"recruiter_chats": [-100555]}))
    assert chat.sent[1].startswith("✅")


async def test_second_copy_running_is_explained_plainly(caplog):
    context = SimpleNamespace(error=Conflict("terminated by other getUpdates request"))
    with caplog.at_level(logging.ERROR):
        await bot.on_error(None, context)
    assert "Another copy of this bot is running" in caplog.text


def test_missing_token_exits_with_a_clear_message(monkeypatch, capsys):
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    with pytest.raises(SystemExit) as exit_info:
        bot.main()
    assert exit_info.value.code == 1
    assert "BOT_TOKEN is not set" in capsys.readouterr().err


def test_bad_chat_id_exits_with_a_clear_message(monkeypatch, capsys):
    monkeypatch.setenv("BOT_TOKEN", "123456:TEST")
    monkeypatch.setenv("RECRUITER_CHAT_ID", "@recruiters")
    with pytest.raises(SystemExit):
        bot.main()
    assert "not a chat ID" in capsys.readouterr().err


def test_normal_logs_go_to_stdout_and_errors_to_stderr(capsys):
    bot.configure_logging()
    bot.log.info("all good")
    bot.log.error("real problem")
    out, err = capsys.readouterr()
    assert "all good" in out and "all good" not in err
    assert "real problem" in err and "real problem" not in out


# --- routing with real Telegram objects --------------------------------------

from telegram import Update  # noqa: E402

PRIVATE_CHAT = {"id": 42, "type": "private", "first_name": "Dilnoza"}
GROUP_CHAT = {"id": -100555, "type": "supergroup", "title": "Recruiters"}
FROM = {"id": 42, "is_bot": False, "first_name": "Dilnoza"}


def make_app():
    app = bot.build_app("123456:TEST", [])
    # A running bot learns its own username at startup (get_me); /id@rush_bot needs it.
    app.bot._bot_user = User(id=1, first_name="Bot", is_bot=True, username="rush_bot")
    return app


def routed_to(app, update_json):
    update = Update.de_json(update_json, app.bot)
    for handler in app.handlers[0]:
        if handler.check_update(update):
            return handler.callback.__name__
    return None


def message(chat=PRIVATE_CHAT, **fields):
    return {"update_id": 1, "message": {"message_id": 1, "date": 0, "chat": chat, "from": FROM, **fields}}


@pytest.mark.parametrize(
    ("update_json", "expected"),
    [
        (message(text="/start", entities=[{"type": "bot_command", "offset": 0, "length": 6}]), "start"),
        (message(text="/id", entities=[{"type": "bot_command", "offset": 0, "length": 3}]), "show_chat_id"),
        (message(text="+998 90 123 45 67"), "text_received"),
        (message(contact={"phone_number": "998901234567", "first_name": "D", "user_id": 42}), "contact_received"),
        (message(document={"file_id": "F", "file_unique_id": "U", "file_name": "cv.pdf"}), "document_received"),
        (message(photo=[{"file_id": "P", "file_unique_id": "U", "width": 1, "height": 1}]), "wrong_media"),
        # A GIF also carries a "document" field; it must count as wrong media.
        (message(animation={"file_id": "A", "file_unique_id": "U", "width": 1, "height": 1, "duration": 1},
                 document={"file_id": "A", "file_unique_id": "U", "file_name": "x.mp4"}), "wrong_media"),
        # Groups: the bot only answers /id there.
        (message(chat=GROUP_CHAT, text="hello"), None),
        (message(chat=GROUP_CHAT, document={"file_id": "F", "file_unique_id": "U", "file_name": "cv.pdf"}), None),
        (message(chat=GROUP_CHAT, text="/id", entities=[{"type": "bot_command", "offset": 0, "length": 3}]), "show_chat_id"),
        # Edited messages are ignored instead of crashing.
        ({"update_id": 1, "edited_message": {"message_id": 1, "date": 0, "edit_date": 1, "chat": PRIVATE_CHAT,
                                              "from": FROM, "text": "+998 90 123 45 67"}}, None),
        ({"update_id": 1, "callback_query": {"id": "q", "from": FROM, "chat_instance": "c", "data": "lang:uz",
                                              "message": {"message_id": 1, "date": 0, "chat": PRIVATE_CHAT}}},
         "language_chosen"),
    ],
)
def test_routing(update_json, expected):
    app = make_app()
    assert routed_to(app, update_json) == expected


def my_chat_member(old_status, new_status, chat=GROUP_CHAT):
    me = {"id": 1, "is_bot": True, "first_name": "Bot"}
    admin_rights = dict.fromkeys(
        ["can_be_edited", "is_anonymous", "can_manage_chat", "can_delete_messages",
         "can_manage_video_chats", "can_restrict_members", "can_promote_members",
         "can_change_info", "can_invite_users", "can_post_stories", "can_edit_stories",
         "can_delete_stories"], False)
    extra = {"kicked": {"until_date": 0}, "administrator": admin_rights}

    def member(status):
        return {"status": status, "user": me, **extra.get(status, {})}
    return {"update_id": 1, "my_chat_member": {
        "chat": chat, "from": FROM, "date": 0,
        "old_chat_member": member(old_status), "new_chat_member": member(new_status)}}


@pytest.mark.parametrize(
    ("old", "new", "posts_id"),
    [("left", "member", True), ("kicked", "administrator", True),
     ("member", "administrator", False), ("member", "left", False)],
)
async def test_bot_posts_chat_id_when_added_to_a_group(old, new, posts_id):
    app = make_app()
    update = Update.de_json(my_chat_member(old, new), app.bot)
    assert routed_to(app, my_chat_member(old, new)) == "added_to_chat"

    sent = []

    async def send_message(chat_id, text, parse_mode=None):
        sent.append((chat_id, text))

    context = SimpleNamespace(bot=SimpleNamespace(send_message=send_message), bot_data={"recruiter_chats": []})
    await bot.added_to_chat(update, context)
    assert bool(sent) is posts_id
    if posts_id:
        assert sent[0][0] == -100555 and "-100555" in sent[0][1]


async def test_bot_stays_quiet_when_a_person_starts_it():
    app = bot.build_app("123456:TEST", [])
    update = Update.de_json(my_chat_member("left", "member", chat=PRIVATE_CHAT), app.bot)
    context = SimpleNamespace(bot=None, bot_data={"recruiter_chats": []})
    await bot.added_to_chat(update, context)  # would fail on bot=None if it tried to send
