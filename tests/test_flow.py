"""End-to-end handler flows against the fake Telegram layer."""

from __future__ import annotations

import pytest

from rush_bot import handlers
from tests.conftest import (
    RECRUITER_CHAT,
    FakeContact,
    FakeDocument,
    FakeMessage,
    FakeUpdate,
    FakeUser,
)

pytestmark = pytest.mark.asyncio


def _update(**kwargs) -> FakeUpdate:
    msg = FakeMessage(**{k: v for k, v in kwargs.items() if k != "user"})
    user = kwargs.get("user") or FakeUser()
    return FakeUpdate(effective_message=msg, effective_user=user)


def _last(update: FakeUpdate) -> str:
    assert update.effective_message.replies, "handler sent no reply"
    return update.effective_message.replies[-1]["text"]


def _all_text(update: FakeUpdate) -> str:
    return "\n".join(r["text"] for r in update.effective_message.replies)


# --------------------------------------------------------------- happy path

async def test_full_happy_path(context, bot, storage):
    # 1. /start greets and asks for the phone number
    u = _update(text="/start")
    await handlers.start(u, context)
    assert "Assalomu alaykum" in _all_text(u)       # Uzbek locale honoured
    assert "telefon raqamingizni" in _all_text(u).lower()

    # 2. candidate taps the share-contact button
    u = _update(contact=FakeContact("+998901234567"))
    await handlers.contact_received(u, context)
    assert "+998901234567" in _last(u)
    assert storage.get_phone(42) == "+998901234567"

    # 3. candidate sends a PDF -> it reaches the recruiter
    u = _update(document=FakeDocument("cv.pdf", "application/pdf"))
    await handlers.document_received(u, context)

    assert len(bot.sent_documents) == 1
    sent = bot.sent_documents[0]
    assert sent["chat_id"] == RECRUITER_CHAT
    assert sent["document"] == "FILE_ID_1"
    assert sent["filename"] == "cv.pdf"
    assert "+998901234567" in sent["caption"]        # number travels with file
    assert "Dilnoza Karimova" in sent["caption"]
    assert "@dilnoza" in sent["caption"]
    assert "Rahmat" in _last(u)                      # confirmation in Uzbek


async def test_docx_is_accepted(context, bot, storage):
    storage.upsert_candidate(42, phone="+998901112233")
    doc = FakeDocument(
        "resume.docx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    await handlers.document_received(_update(document=doc), context)
    assert len(bot.sent_documents) == 1


async def test_typed_phone_number_is_accepted(context, storage):
    u = _update(text="+998 90 123 45 67")
    await handlers.text_received(u, context)
    assert storage.get_phone(42) == "+998901234567"


# ------------------------------------------------------------ wrong file type

@pytest.mark.parametrize(
    "name,mime",
    [
        ("cv.jpg", "image/jpeg"),
        ("cv.doc", "application/msword"),
        ("cv.txt", "text/plain"),
        ("cv.zip", "application/zip"),
        ("cv.pages", None),
        ("resume.pdf.exe", "application/pdf"),
    ],
)
async def test_wrong_format_is_refused_politely(context, bot, storage, name, mime):
    storage.upsert_candidate(42, phone="+998901112233")
    u = _update(document=FakeDocument(name, mime))
    await handlers.document_received(u, context)

    assert bot.sent_documents == [], "a bad file must never reach the recruiter"
    reply = _last(u)
    assert "PDF / DOCX" in reply          # says exactly what to send
    assert name in reply                  # names the file they sent
    assert "Rahmat" in reply              # polite, and in their language


async def test_rejection_language_follows_the_message(context, storage):
    """The refusal is written in the language of the message that triggered it."""
    storage.upsert_candidate(42, phone="+998901112233")

    cases = {
        "ru": ("Вот моё резюме, спасибо", "Спасибо"),
        "en": ("Hello, here is my resume, thanks", "Thank you"),
        "tr": ("Merhaba, özgeçmişim, teşekkürler", "Teşekkürler"),
        "uk": ("Привіт, дякую, ось резюме", "Дякую"),
    }
    for lang, (caption, marker) in cases.items():
        msg = FakeMessage(
            caption=caption, document=FakeDocument("cv.jpg", "image/jpeg")
        )
        u = FakeUpdate(effective_message=msg)
        await handlers.document_received(u, context)
        assert marker in _last(u), f"{lang}: got {_last(u)!r}"


async def test_photo_gets_the_photo_specific_advice(context, bot, storage):
    storage.upsert_candidate(42, phone="+998901112233")
    u = _update(photo=["photo_file_id"])
    await handlers.wrong_media(u, context)
    assert bot.sent_documents == []
    assert "rasmi yoki skrinshotini" in _last(u)   # "photo or screenshot" (uz)


async def test_pasted_text_resume_is_redirected(context, storage):
    storage.upsert_candidate(42, phone="+998901112233")
    u = _update(text="Dilnoza Karimova, 5 yil tajriba, Python dasturchi, Toshkent")
    await handlers.text_received(u, context)
    assert "PDF / DOCX" in _last(u)


async def test_oversized_file_is_refused(context, bot, storage, settings):
    storage.upsert_candidate(42, phone="+998901112233")
    big = FakeDocument("cv.pdf", "application/pdf", file_size=25 * 1024 * 1024)
    u = _update(document=big)
    await handlers.document_received(u, context)
    assert bot.sent_documents == []
    assert "20 MB" in _last(u)


async def test_renamed_executable_is_caught_by_content_check(
    settings, storage, bot, tmp_path
):
    from dataclasses import replace

    from tests.conftest import FakeContext

    ctx = FakeContext(replace(settings, verify_content=True), storage, bot)
    storage.upsert_candidate(42, phone="+998901112233")

    doc = FakeDocument("cv.pdf", "application/pdf", content=b"MZ\x90\x00 evil")
    u = _update(document=doc)
    await handlers.document_received(u, ctx)

    assert bot.sent_documents == [], "renamed executable must not be forwarded"
    assert "PDF / DOCX" in _last(u)


# --------------------------------------------------------------- phone gating

async def test_file_without_phone_is_held_then_released(context, bot, storage):
    # CV arrives first: held, not forwarded, and the bot asks for the number.
    u1 = _update(document=FakeDocument("cv.pdf", "application/pdf"))
    await handlers.document_received(u1, context)
    assert bot.sent_documents == []
    assert context.user_data["pending_file_id"] == "FILE_ID_1"
    assert "telefon raqamingiz" in _last(u1).lower()

    # Number arrives: the held CV goes out automatically, no re-upload needed.
    u2 = _update(contact=FakeContact("+998909998877"))
    await handlers.contact_received(u2, context)

    assert len(bot.sent_documents) == 1
    assert "+998909998877" in bot.sent_documents[0]["caption"]
    assert "pending_file_id" not in context.user_data


async def test_garbage_instead_of_phone_asks_again(context, storage):
    storage.upsert_candidate(42, awaiting_phone=True)
    u = _update(text="qanday qilib yuboraman?")
    await handlers.text_received(u, context)
    assert "oʻxshamaydi" in _last(u)      # "doesn't look like a phone" (uz)


async def test_require_phone_can_be_switched_off(settings, storage, bot):
    from dataclasses import replace

    from tests.conftest import FakeContext

    ctx = FakeContext(replace(settings, require_phone=False), storage, bot)
    u = _update(document=FakeDocument("cv.pdf", "application/pdf"))
    await handlers.document_received(u, ctx)
    assert len(bot.sent_documents) == 1
    assert "—" in bot.sent_documents[0]["caption"]   # no phone on the card


# ----------------------------------------------------------- recruiter side

async def test_register_requires_the_secret(context, storage):
    u = _update(text="/register wrong")
    context.args = ["wrong"]
    await handlers.register(u, context)
    assert storage.recruiter_chat_ids() == []
    assert "Wrong or missing secret" in _last(u)


async def test_register_adds_the_chat(context, storage):
    u = _update(text="/register s3cret")
    context.args = ["s3cret"]
    await handlers.register(u, context)
    assert 42 in storage.recruiter_chat_ids()

    # idempotent
    u2 = _update(text="/register s3cret")
    context.args = ["s3cret"]
    await handlers.register(u2, context)
    assert storage.recruiter_chat_ids().count(42) == 1
    assert "already" in _last(u2)


async def test_unregister_removes_the_chat(context, storage):
    storage.add_recruiter(42, "Hiring group")
    u = _update(text="/unregister")
    await handlers.unregister(u, context)
    assert storage.recruiter_chat_ids() == []


async def test_registered_chats_receive_in_addition_to_env(context, bot, storage):
    storage.add_recruiter(999111, "Second recruiter")
    storage.upsert_candidate(42, phone="+998901112233")
    await handlers.document_received(
        _update(document=FakeDocument("cv.pdf", "application/pdf")), context
    )
    assert {d["chat_id"] for d in bot.sent_documents} == {RECRUITER_CHAT, 999111}


async def test_candidate_told_when_delivery_fails(context, bot, storage):
    bot.fail_chats = {RECRUITER_CHAT}
    storage.upsert_candidate(42, phone="+998901112233")
    u = _update(document=FakeDocument("cv.pdf", "application/pdf"))
    await handlers.document_received(u, context)
    assert bot.sent_documents == []
    assert "xatolik" in _last(u)          # error message, in Uzbek


async def test_no_recruiter_configured_is_reported(settings, storage, bot):
    from dataclasses import replace

    from tests.conftest import FakeContext

    ctx = FakeContext(replace(settings, recruiter_chat_ids=[]), storage, bot)
    storage.upsert_candidate(42, phone="+998901112233")
    u = _update(document=FakeDocument("cv.pdf", "application/pdf"))
    await handlers.document_received(u, ctx)
    assert "xatolik" in _last(u)


# ------------------------------------------------------------------ logging

async def test_submissions_are_logged(context, storage, bot):
    storage.upsert_candidate(42, phone="+998901112233")
    await handlers.document_received(
        _update(document=FakeDocument("cv.pdf", "application/pdf")), context
    )
    await handlers.document_received(
        _update(document=FakeDocument("cv.jpg", "image/jpeg")), context
    )
    s = storage.stats()
    assert s["accepted"] == 1
    assert s["rejected"] == 1
