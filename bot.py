"""Rush Recruiter Bot.

Candidates pick Uzbek or Russian, share a phone number and send a CV as PDF or
DOCX. The bot sends the file, with the phone number, to the recruiters' chat.

Settings (Railway -> your service -> Variables):
    BOT_TOKEN          token from @BotFather (required)
    RECRUITER_CHAT_ID  chat that receives CVs; several allowed, comma-separated

Nothing is stored on disk. If the bot restarts, a candidate who was halfway
through is simply asked for whatever is missing again.
"""

from __future__ import annotations

import html
import logging
import os
import re
import sys
from datetime import datetime, timedelta, timezone

from telegram import (
    Chat,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update,
    User,
)
from telegram.constants import ChatMemberStatus, ParseMode
from telegram.error import (
    BadRequest,
    ChatMigrated,
    Conflict,
    InvalidToken,
    NetworkError,
    TelegramError,
)
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import texts

log = logging.getLogger("rush_bot")

ALLOWED_EXTENSIONS = (".pdf", ".docx")
TASHKENT = timezone(timedelta(hours=5))  # fixed offset: no tzdata needed in the image
# New messages in private chats. Edited messages are ignored: their
# update.message is empty, and re-processing an edit is never useful here.
PRIVATE = filters.ChatType.PRIVATE & filters.UpdateType.MESSAGE


# --- small helpers -----------------------------------------------------------


def env(name: str) -> str:
    """Read a variable, forgiving stray spaces or quotes pasted into Railway."""
    return os.environ.get(name, "").strip().strip("\"'").strip()


def parse_chat_ids(raw: str) -> list[int]:
    ids = []
    for part in raw.replace(";", ",").split(","):
        part = part.strip().strip("\"'")
        if not part:
            continue
        try:
            ids.append(int(part))
        except ValueError:
            raise ValueError(
                f"RECRUITER_CHAT_ID contains {part!r}, which is not a chat ID. "
                "It must be a number, like 123456789 or -1001234567890."
            ) from None
    return ids


def normalize_phone(raw: str) -> str | None:
    """'+998 90 123-45-67', '998901234567' or '90 123 45 67' -> '+998901234567'."""
    cleaned = re.sub(r"[\s\-()]", "", raw or "")
    if not re.fullmatch(r"\+?\d{9,15}", cleaned):
        return None
    digits = cleaned.lstrip("+")
    if len(digits) == 9:  # local Uzbek number without the country code
        digits = "998" + digits
    return "+" + digits


def is_allowed_file(file_name: str | None) -> bool:
    return bool(file_name) and file_name.lower().endswith(ALLOWED_EXTENSIONS)


def t(context: ContextTypes.DEFAULT_TYPE, key: str) -> str:
    """Text in the candidate's language; both languages if none chosen yet."""
    lang = context.user_data.get("lang")
    if lang in texts.TEXTS:
        return texts.TEXTS[lang][key]
    return texts.TEXTS["uz"][key] + "\n\n" + texts.TEXTS["ru"][key]


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(label, callback_data=f"lang:{code}")]
         for code, label in texts.LANGUAGES.items()]
    )


def phone_keyboard(context: ContextTypes.DEFAULT_TYPE) -> ReplyKeyboardMarkup:
    lang = context.user_data.get("lang")
    label = texts.TEXTS[lang]["phone_button"] if lang in texts.TEXTS else texts.PHONE_BUTTON_BOTH
    return ReplyKeyboardMarkup(
        [[KeyboardButton(label, request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def recruiter_card(user: User, phone: str, lang: str | None, when: datetime) -> str:
    name = html.escape(user.full_name or "—")
    username = f"@{user.username}" if user.username else "—"
    return "\n".join(
        [
            texts.CARD_TITLE,
            "",
            f'👤 <a href="tg://user?id={user.id}">{name}</a>',
            f"📱 {html.escape(phone)}",
            f"💬 {html.escape(username)}",
            f"🌐 Язык: {texts.CARD_LANGUAGE.get(lang, '—')}",
            f"🕒 {when.astimezone(TASHKENT):%d.%m.%Y %H:%M}",
        ]
    )


def chat_id_message(chat_id: int, recruiter_chats: list[int]) -> str:
    template = texts.CHAT_CONNECTED if chat_id in recruiter_chats else texts.CHAT_NOT_CONNECTED
    return template.format(chat_id=chat_id)


# --- candidate flow ----------------------------------------------------------


async def next_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Ask for whatever is still missing; send the CV once everything is there."""
    data = context.user_data
    chat = update.effective_chat

    if data.get("lang") not in texts.TEXTS:
        await chat.send_message(texts.CHOOSE_LANGUAGE, reply_markup=language_keyboard())
    elif not data.get("phone"):
        key = "cv_waiting_for_phone" if data.get("cv") else "ask_phone"
        await chat.send_message(t(context, key), reply_markup=phone_keyboard(context))
    elif data.get("cv"):
        await deliver_cv(update, context)
    else:
        await chat.send_message(t(context, "ask_cv"), reply_markup=ReplyKeyboardRemove())


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.clear()
    await next_step(update, context)


async def language_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    lang = query.data.removeprefix("lang:")
    if lang not in texts.TEXTS:
        return
    context.user_data["lang"] = lang
    try:
        await query.edit_message_text(texts.TEXTS[lang]["language_set"])
    except BadRequest:
        pass  # tapped twice, or the message is too old to edit; harmless
    await next_step(update, context)


async def save_phone(update: Update, context: ContextTypes.DEFAULT_TYPE, phone: str) -> None:
    context.user_data["phone"] = phone
    await update.effective_chat.send_message(
        t(context, "phone_saved"), reply_markup=ReplyKeyboardRemove()
    )
    await next_step(update, context)


async def contact_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    contact = update.message.contact
    if contact.user_id != update.effective_user.id:
        await update.message.reply_text(
            t(context, "not_your_contact"), reply_markup=phone_keyboard(context)
        )
        return
    phone = normalize_phone(contact.phone_number) or contact.phone_number
    await save_phone(update, context, phone)


async def text_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.user_data.get("phone"):
        phone = normalize_phone(update.message.text)
        if phone:
            await save_phone(update, context, phone)
            return
    await next_step(update, context)


async def document_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    document = update.message.document
    if not is_allowed_file(document.file_name):
        await update.message.reply_text(t(context, "wrong_format"))
        return
    context.user_data["cv"] = document.file_id
    await next_step(update, context)


async def wrong_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(t(context, "wrong_media"))


async def deliver_cv(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    data = context.user_data
    file_id = data.pop("cv")
    user = update.effective_user
    chat = update.effective_chat
    targets = context.bot_data.get("recruiter_chats", [])

    if not targets:
        log.error(
            "A candidate sent a CV, but RECRUITER_CHAT_ID is not set, so it has "
            "nowhere to go. Add the bot to your recruiters' group to get the ID."
        )
        await chat.send_message(t(context, "send_failed"))
        return

    caption = recruiter_card(user, data["phone"], data.get("lang"), datetime.now(timezone.utc))
    delivered = 0
    for chat_id in targets:
        try:
            await send_cv(context, chat_id, file_id, caption)
            delivered += 1
        except TelegramError as exc:
            log.error(
                "Could not send a CV to chat %s: %s. Is the bot a member of that "
                "chat, and is RECRUITER_CHAT_ID correct?",
                chat_id,
                exc,
            )

    if delivered:
        log.info("CV from user %s sent to %d recruiter chat(s).", user.id, delivered)
        await chat.send_message(t(context, "sent"), reply_markup=ReplyKeyboardRemove())
    else:
        await chat.send_message(t(context, "send_failed"))


async def send_cv(context: ContextTypes.DEFAULT_TYPE, chat_id: int, file_id: str, caption: str) -> None:
    try:
        await context.bot.send_document(
            chat_id, document=file_id, caption=caption, parse_mode=ParseMode.HTML
        )
    except ChatMigrated as exc:
        # A group became a supergroup and got a new ID. Deliver anyway, and say so.
        log.warning(
            "Chat %s was upgraded and now has the ID %s. Put the new ID in "
            "RECRUITER_CHAT_ID.",
            chat_id,
            exc.new_chat_id,
        )
        await context.bot.send_document(
            exc.new_chat_id, document=file_id, caption=caption, parse_mode=ParseMode.HTML
        )


# --- recruiter setup ---------------------------------------------------------


async def show_chat_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    await chat.send_message(
        chat_id_message(chat.id, context.bot_data.get("recruiter_chats", [])),
        parse_mode=ParseMode.HTML,
    )


async def added_to_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """When the bot joins a group, post that group's ID so it can go in Railway."""
    change = update.my_chat_member
    if change.chat.type == Chat.PRIVATE:
        return
    joined = change.old_chat_member.status in (
        ChatMemberStatus.LEFT,
        ChatMemberStatus.BANNED,
    ) and change.new_chat_member.status in (
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.ADMINISTRATOR,
    )
    if not joined:
        return
    log.info("Added to chat %r, ID %s.", change.chat.title, change.chat.id)
    await context.bot.send_message(
        change.chat.id,
        chat_id_message(change.chat.id, context.bot_data.get("recruiter_chats", [])),
        parse_mode=ParseMode.HTML,
    )


# --- errors and startup ------------------------------------------------------


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    error = context.error
    if isinstance(error, Conflict):
        log.error(
            "Another copy of this bot is running with the same BOT_TOKEN (maybe on "
            "your computer, or a second Railway service). Only one copy can work: "
            "stop the other one."
        )
    elif isinstance(error, NetworkError) and not isinstance(error, BadRequest):
        log.warning("Telegram connection hiccup (%s). Retrying by itself.", error)
    else:
        log.error("Something went wrong while handling a message.", exc_info=error)


async def post_init(app: Application) -> None:
    log.info("Bot @%s is connected to Telegram.", app.bot.username)
    targets = app.bot_data["recruiter_chats"]
    if not targets:
        log.warning(
            "RECRUITER_CHAT_ID is not set yet, so CVs have nowhere to go. Add the "
            "bot to your recruiters' group: it will post the chat ID there."
        )
    for chat_id in targets:
        try:
            chat = await app.bot.get_chat(chat_id)
            log.info("CVs will go to %r (ID %s).", chat.title or chat.full_name, chat_id)
        except TelegramError as exc:
            log.error(
                "The bot cannot reach recruiter chat %s (%s). For a group: add the "
                "bot to it. For a person: they must open the bot and press Start.",
                chat_id,
                exc,
            )
        except Exception as exc:  # only a startup check: never let it stop the bot
            log.warning("Could not check recruiter chat %s (%s).", chat_id, exc)


def build_app(token: str, recruiter_chats: list[int]) -> Application:
    app = Application.builder().token(token).post_init(post_init).build()
    app.bot_data["recruiter_chats"] = recruiter_chats

    app.add_handler(CommandHandler("id", show_chat_id))
    app.add_handler(ChatMemberHandler(added_to_chat, ChatMemberHandler.MY_CHAT_MEMBER))
    app.add_handler(CallbackQueryHandler(language_chosen, pattern=r"^lang:"))

    # Candidates: private chats only. In groups the bot stays silent.
    app.add_handler(CommandHandler("start", start, filters=PRIVATE))
    app.add_handler(MessageHandler(PRIVATE & filters.CONTACT, contact_received))
    app.add_handler(
        MessageHandler(
            PRIVATE
            & (
                filters.PHOTO
                | filters.VIDEO
                | filters.VIDEO_NOTE
                | filters.ANIMATION
                | filters.AUDIO
                | filters.VOICE
                | filters.Sticker.ALL
                | filters.LOCATION
            ),
            wrong_media,
        )
    )
    app.add_handler(MessageHandler(PRIVATE & filters.Document.ALL, document_received))
    app.add_handler(MessageHandler(PRIVATE & filters.TEXT, text_received))

    app.add_error_handler(on_error)
    return app


def hide_startup_traceback(record: logging.LogRecord) -> bool:
    """When startup fails, the library prints a long traceback ending in
    "Aborting". main() already explains the cause in one sentence, so skip it.
    (While running, the library retries forever and never logs "Aborting".)"""
    return not (record.name.startswith("telegram") and "Aborting" in record.getMessage())


def configure_logging() -> None:
    """Normal lines to stdout, real errors to stderr.

    Railway shows every stderr line as a red error, so sending everything there
    (Python's default) hides real problems in a wall of red.
    """
    formatter = logging.Formatter("%(asctime)s %(levelname)-7s %(message)s")
    out = logging.StreamHandler(sys.stdout)
    out.setFormatter(formatter)
    out.addFilter(lambda record: record.levelno < logging.ERROR)
    err = logging.StreamHandler(sys.stderr)
    err.setFormatter(formatter)
    err.setLevel(logging.ERROR)
    err.addFilter(hide_startup_traceback)

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers[:] = [out, err]
    # httpx logs every request to Telegram; that is one line every few seconds.
    logging.getLogger("httpx").setLevel(logging.WARNING)


def main() -> None:
    configure_logging()

    token = env("BOT_TOKEN")
    if not token:
        log.error(
            "BOT_TOKEN is not set. Add it in Railway -> your service -> Variables "
            "(the token from @BotFather, without quotes)."
        )
        sys.exit(1)

    try:
        recruiter_chats = parse_chat_ids(env("RECRUITER_CHAT_ID") or env("RECRUITER_CHAT_IDS"))
    except ValueError as exc:
        log.error("%s", exc)
        sys.exit(1)

    log.info("Starting...")
    app = build_app(token, recruiter_chats)
    try:
        app.run_polling(allowed_updates=Update.ALL_TYPES)
    except InvalidToken:
        log.error(
            "Telegram rejected BOT_TOKEN. Copy it again from @BotFather (/mybots -> "
            "your bot -> API Token) into Railway -> Variables, without spaces or quotes."
        )
        sys.exit(1)
    except NetworkError as exc:
        log.error("Could not reach Telegram (%s). Railway will restart the bot.", exc)
        sys.exit(1)
    except TelegramError as exc:
        log.error("Telegram refused to start the bot: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
