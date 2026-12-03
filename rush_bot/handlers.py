"""Telegram handlers: candidate side and recruiter side."""

from __future__ import annotations

import html
import logging
import secrets
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from telegram import (
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update,
)
from telegram.constants import ChatType, ParseMode
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from .admin_i18n import admin_lang, at
from .config import Settings
from .i18n import t
from .invites import (
    deep_link,
    looks_like_code,
    new_code,
    normalize_code,
)
from .langdetect import pick_language
from .storage import Storage
from .vetting import (
    content_matches_extension,
    is_accepted_document,
    normalize_phone,
)

log = logging.getLogger(__name__)


# --------------------------------------------------------------------- helpers

def _settings(context: ContextTypes.DEFAULT_TYPE) -> Settings:
    return context.application.bot_data["settings"]


def _storage(context: ContextTypes.DEFAULT_TYPE) -> Storage:
    return context.application.bot_data["storage"]


def _lang_for(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    """Language to answer in: this message's text first, then client locale."""
    st = _settings(context)
    store = _storage(context)
    msg = update.effective_message
    user = update.effective_user
    text = (msg.text or msg.caption) if msg else None
    row = store.get_candidate(user.id) if user else None
    stored = row["lang"] if row else None
    lang = pick_language(
        text,
        user.language_code if user else None,
        stored,
        st.default_lang,
    )
    if user and lang != stored:
        store.upsert_candidate(user.id, lang=lang)
    return lang


def _fmt(context: ContextTypes.DEFAULT_TYPE) -> dict[str, object]:
    st = _settings(context)
    return {"formats": st.accepted_label, "max_mb": st.max_file_mb}


def _phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton(t(lang, "btn_phone"), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


async def _reply(update: Update, text: str, **kwargs: object) -> None:
    msg = update.effective_message
    if msg is not None:
        await msg.reply_text(text, **kwargs)  # type: ignore[arg-type]


def _recruiter_targets(context: ContextTypes.DEFAULT_TYPE) -> list[int]:
    """Env-configured recruiters plus any registered at runtime, deduped."""
    st = _settings(context)
    seen: list[int] = list(st.recruiter_chat_ids)
    for chat_id in _storage(context).recruiter_chat_ids():
        if chat_id not in seen:
            seen.append(chat_id)
    return seen


def _candidate_card(
    update: Update, context: ContextTypes.DEFAULT_TYPE, phone: str | None
) -> str:
    """HTML caption the recruiter sees above the attached CV."""
    st = _settings(context)
    user = update.effective_user
    assert user is not None
    name = html.escape(user.full_name or "—")
    username = f"@{user.username}" if user.username else "—"
    try:
        now = datetime.now(ZoneInfo(st.timezone))
    except Exception:  # unknown tz name in config
        now = datetime.now()
    lines = [
        "📨 <b>New CV</b>",
        f"👤 <b>Name:</b> {name}",
        f"📱 <b>Phone:</b> <code>{html.escape(phone or '—')}</code>",
        f"💬 <b>Telegram:</b> {html.escape(username)}",
        f"🆔 <b>User ID:</b> <code>{user.id}</code>",
        f"🕒 {now:%Y-%m-%d %H:%M} ({html.escape(st.timezone)})",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------- candidate: basics

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_chat and update.effective_chat.type != ChatType.PRIVATE:
        return

    # A recruiter opening an invite link arrives here as /start join_RR-....
    args = context.args or []
    if args and args[0].lower().startswith("join_"):
        await join(update, context, code_text=args[0])
        return

    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    assert user is not None
    lang = _lang_for(update, context)
    store.upsert_candidate(
        user.id,
        full_name=user.full_name,
        username=user.username,
        lang=lang,
    )
    await _reply(update, t(lang, "greeting", **_fmt(context)))

    if st.require_phone and not store.get_phone(user.id):
        store.upsert_candidate(user.id, awaiting_phone=True)
        await _reply(
            update,
            t(lang, "ask_phone"),
            reply_markup=_phone_keyboard(lang),
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _lang_for(update, context)
    await _reply(update, t(lang, "help", **_fmt(context)))


async def phone_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Let a candidate re-enter their phone number."""
    store = _storage(context)
    user = update.effective_user
    assert user is not None
    lang = _lang_for(update, context)
    store.upsert_candidate(user.id, awaiting_phone=True)
    await _reply(
        update, t(lang, "ask_phone"), reply_markup=_phone_keyboard(lang)
    )


async def contact_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """The candidate tapped the 'share my number' button."""
    store = _storage(context)
    user = update.effective_user
    msg = update.effective_message
    assert user is not None and msg is not None and msg.contact is not None
    lang = _lang_for(update, context)

    phone = normalize_phone(msg.contact.phone_number) or msg.contact.phone_number
    store.upsert_candidate(
        user.id,
        phone=phone,
        full_name=user.full_name,
        username=user.username,
        awaiting_phone=False,
    )
    await _reply(
        update,
        t(lang, "phone_saved", phone=phone, **_fmt(context)),
        reply_markup=ReplyKeyboardRemove(),
    )
    await flush_pending_file(update, context)


async def text_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Plain text: either the phone number we are waiting for, or a nudge."""
    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    msg = update.effective_message
    assert user is not None and msg is not None

    # A pasted invite code is a recruiter joining, not a candidate talking.
    if looks_like_code(msg.text):
        await join(update, context, code_text=msg.text)
        return

    lang = _lang_for(update, context)

    row = store.get_candidate(user.id)
    awaiting = bool(row["awaiting_phone"]) if row else True
    has_phone = bool(row["phone"]) if row else False

    if st.require_phone and not has_phone:
        phone = normalize_phone(msg.text)
        if phone:
            store.upsert_candidate(
                user.id,
                phone=phone,
                full_name=user.full_name,
                username=user.username,
                awaiting_phone=False,
            )
            await _reply(
                update,
                t(lang, "phone_saved", phone=phone, **_fmt(context)),
                reply_markup=ReplyKeyboardRemove(),
            )
            await flush_pending_file(update, context)
            return
        if awaiting:
            await _reply(
                update,
                t(lang, "invalid_phone"),
                reply_markup=_phone_keyboard(lang),
            )
            return
        store.upsert_candidate(user.id, awaiting_phone=True)
        await _reply(
            update,
            t(lang, "need_phone_first"),
            reply_markup=_phone_keyboard(lang),
        )
        return

    # Phone already on file: they are chatting, or pasted a CV as text.
    await _reply(update, t(lang, "text_not_accepted", **_fmt(context)))


async def wrong_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Photos, voice notes, videos, stickers, audio — anything but a document."""
    store = _storage(context)
    user = update.effective_user
    msg = update.effective_message
    assert user is not None and msg is not None
    lang = _lang_for(update, context)

    key = "photo_not_accepted" if msg.photo else "media_not_accepted"
    store.log_submission(
        user.id,
        phone=store.get_phone(user.id),
        file_name=None,
        file_id=None,
        mime=None,
        size=None,
        accepted=False,
        reason="not-a-document",
    )
    await _reply(update, t(lang, key, **_fmt(context)))


# ------------------------------------------------------- candidate: documents

async def document_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    msg = update.effective_message
    assert user is not None and msg is not None
    doc = msg.document
    assert doc is not None
    lang = _lang_for(update, context)

    file_name = doc.file_name or ""
    phone = store.get_phone(user.id)

    # 1. Right format?
    if not is_accepted_document(file_name, doc.mime_type, st.accepted_extensions):
        store.log_submission(
            user.id,
            phone=phone,
            file_name=file_name,
            file_id=doc.file_id,
            mime=doc.mime_type,
            size=doc.file_size,
            accepted=False,
            reason="wrong-format",
        )
        await _reply(
            update,
            t(
                lang,
                "wrong_format",
                filename=file_name or "—",
                **_fmt(context),
            ),
        )
        return

    # 2. Not too big?
    if doc.file_size and doc.file_size > st.max_file_mb * 1024 * 1024:
        store.log_submission(
            user.id,
            phone=phone,
            file_name=file_name,
            file_id=doc.file_id,
            mime=doc.mime_type,
            size=doc.file_size,
            accepted=False,
            reason="too-big",
        )
        await _reply(update, t(lang, "too_big", **_fmt(context)))
        return

    # 3. Is it really that format, or an executable wearing a .pdf name?
    if st.verify_content:
        try:
            tg_file = await doc.get_file()
            head = bytes(await tg_file.download_as_bytearray())[:8]
        except TelegramError as exc:
            # Too large to download, or a transient API problem: trust the
            # extension rather than turning a good candidate away.
            log.info("Skipping content check for %s: %s", file_name, exc)
        else:
            if not content_matches_extension(head, file_name):
                store.log_submission(
                    user.id,
                    phone=phone,
                    file_name=file_name,
                    file_id=doc.file_id,
                    mime=doc.mime_type,
                    size=doc.file_size,
                    accepted=False,
                    reason="content-mismatch",
                )
                log.warning(
                    "Content/extension mismatch from user %s: %r",
                    user.id,
                    file_name,
                )
                await _reply(
                    update,
                    t(
                        lang,
                        "wrong_format",
                        filename=file_name or "—",
                        **_fmt(context),
                    ),
                )
                return

    # 4. Phone on file?
    if st.require_phone and not phone:
        store.upsert_candidate(
            user.id,
            full_name=user.full_name,
            username=user.username,
            awaiting_phone=True,
        )
        # Remember the file so they don't have to send it twice.
        context.user_data["pending_file_id"] = doc.file_id
        context.user_data["pending_file_name"] = file_name
        await _reply(
            update,
            t(lang, "need_phone_first"),
            reply_markup=_phone_keyboard(lang),
        )
        return

    await _forward_to_recruiters(
        update,
        context,
        file_id=doc.file_id,
        file_name=file_name,
        mime=doc.mime_type,
        size=doc.file_size,
        phone=phone,
        lang=lang,
    )


async def _forward_to_recruiters(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    *,
    file_id: str,
    file_name: str,
    mime: str | None,
    size: int | None,
    phone: str | None,
    lang: str,
) -> None:
    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    assert user is not None

    targets = _recruiter_targets(context)
    if not targets:
        log.error(
            "No recruiter chat configured — CV from %s (%s) was not delivered.",
            user.id,
            phone,
        )
        await _reply(update, t(lang, "error"))
        return

    caption = _candidate_card(update, context, phone)
    delivered = 0
    for chat_id in targets:
        try:
            await context.bot.send_document(
                chat_id=chat_id,
                document=file_id,
                filename=file_name or None,
                caption=caption,
                parse_mode=ParseMode.HTML,
            )
            delivered += 1
        except TelegramError as exc:
            log.warning("Could not deliver to recruiter chat %s: %s", chat_id, exc)

    store.log_submission(
        user.id,
        phone=phone,
        file_name=file_name,
        file_id=file_id,
        mime=mime,
        size=size,
        accepted=delivered > 0,
        reason=None if delivered else "delivery-failed",
    )

    if delivered == 0:
        await _reply(update, t(lang, "error"))
        return

    context.user_data.pop("pending_file_id", None)
    context.user_data.pop("pending_file_name", None)
    await _reply(
        update,
        t(lang, "received", phone=phone or "—", **_fmt(context)),
        reply_markup=ReplyKeyboardRemove(),
    )


async def flush_pending_file(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """After a phone arrives, send on the CV the candidate already uploaded."""
    store = _storage(context)
    user = update.effective_user
    if user is None:
        return
    file_id = context.user_data.get("pending_file_id")
    if not file_id:
        return
    phone = store.get_phone(user.id)
    if not phone:
        return
    lang = _lang_for(update, context)
    await _forward_to_recruiters(
        update,
        context,
        file_id=file_id,
        file_name=context.user_data.get("pending_file_name", ""),
        mime=None,
        size=None,
        phone=phone,
        lang=lang,
    )


# ------------------------------------------------------------ recruiter side

def _is_owner(context: ContextTypes.DEFAULT_TYPE, user_id: int | None) -> bool:
    if user_id is None:
        return False
    st = _settings(context)
    return user_id in st.owner_ids or _storage(context).is_owner(user_id)


def _alang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    """Admin-side language: the three we ship, else English."""
    return admin_lang(_lang_for(update, context))


def _when(ts: int | None, lang: str, tz: str) -> str:
    if not ts:
        return at(lang, "never")
    try:
        zone = ZoneInfo(tz)
    except Exception:
        zone = None
    return datetime.fromtimestamp(ts, zone).strftime("%Y-%m-%d %H:%M")


async def _deny_non_owner(
    update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str
) -> bool:
    """Reply and return True when the caller is not an owner."""
    user = update.effective_user
    if _is_owner(context, user.id if user else None):
        return False
    await _reply(update, at(lang, "not_owner"))
    log.info("Non-owner %s tried an owner command", user.id if user else "?")
    return True


async def claim(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/claim <ADMIN_SECRET> — one-time bootstrap of the first owner."""
    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    assert user is not None
    lang = _alang(update, context)

    if not st.admin_secret:
        await _reply(update, at(lang, "claim_disabled"))
        return
    if st.owner_ids or store.owner_count():
        await _reply(update, at(lang, "claim_taken"))
        return

    args = context.args or []
    if not args or not secrets.compare_digest(args[0], st.admin_secret):
        log.warning("Failed /claim attempt by user %s", user.id)
        await _reply(update, at(lang, "claim_bad"))
        return

    store.add_owner(user.id, user.full_name)
    log.info("Owner claimed by user %s (%s)", user.id, user.full_name)
    await _reply(update, at(lang, "claim_ok"))


async def invite(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/invite [name] — mint a single-use code for one recruiter."""
    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    assert user is not None
    lang = _alang(update, context)
    if await _deny_non_owner(update, context, lang):
        return

    note = " ".join(context.args or []).strip()[:64]
    code = new_code()
    expires_at = (
        int(time.time()) + st.invite_ttl_hours * 3600
        if st.invite_ttl_hours > 0
        else None
    )
    store.create_invite(
        code, created_by=user.id, note=note or None, expires_at=expires_at
    )
    log.info("Owner %s created invite %s (%s)", user.id, code, note or "no note")

    link = deep_link(context.application.bot_data.get("bot_username"), code)
    await _reply(
        update,
        at(
            lang,
            "invite_created" if link else "invite_created_nolink",
            note=f" — {html.escape(note)}" if note else "",
            link=link or "",
            code=code,
            expires=_when(expires_at, lang, st.timezone),
        ),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


async def join(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    code_text: str | None = None,
) -> None:
    """/join <code> — redeem an invite so this chat receives CVs."""
    st = _settings(context)
    store = _storage(context)
    user = update.effective_user
    chat = update.effective_chat
    assert user is not None and chat is not None
    lang = _alang(update, context)

    window = st.code_attempt_window_minutes * 60
    if store.recent_redeem_attempts(user.id, window) >= st.max_code_attempts:
        log.warning("Throttled invite attempts from user %s", user.id)
        await _reply(
            update,
            at(lang, "throttled", minutes=st.code_attempt_window_minutes),
        )
        return

    raw = code_text if code_text is not None else " ".join(context.args or [])
    code = normalize_code(raw)
    if not code:
        await _reply(update, at(lang, "need_code"), parse_mode=ParseMode.HTML)
        return

    invite_row = store.get_invite(code)
    if invite_row is None:
        store.log_redeem_attempt(user.id)
        log.info("Invalid invite code from user %s", user.id)
        await _reply(update, at(lang, "code_invalid"))
        return
    if invite_row["revoked_at"]:
        await _reply(update, at(lang, "code_revoked"))
        return
    if invite_row["used_at"]:
        await _reply(update, at(lang, "code_used"))
        return
    if invite_row["expires_at"] and invite_row["expires_at"] < int(time.time()):
        await _reply(update, at(lang, "code_expired"))
        return

    # Valid code. Don't burn it if this chat is already on the list.
    if chat.id in _recruiter_targets(context):
        await _reply(update, at(lang, "already_member"))
        return

    is_group = chat.type != ChatType.PRIVATE
    store.add_recruiter(
        chat.id,
        chat.title or user.full_name or str(chat.id),
        user_id=user.id,
        username=user.username,
        chat_type=str(chat.type),
        invited_by=invite_row["created_by"],
        invite_code=code,
    )
    store.mark_invite_used(code, user.id, user.full_name)
    store.clear_redeem_attempts(user.id)
    log.info(
        "Invite %s redeemed by user %s into chat %s", code, user.id, chat.id
    )
    await _reply(update, at(lang, "joined_group" if is_group else "joined"))


async def recruiters(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/recruiters — who currently receives CVs."""
    st = _settings(context)
    store = _storage(context)
    lang = _alang(update, context)
    if await _deny_non_owner(update, context, lang):
        return

    rows = store.list_recruiters()
    known = {r["chat_id"] for r in rows}
    extra = [c for c in st.recruiter_chat_ids if c not in known]
    if not rows and not extra:
        await _reply(update, at(lang, "roster_empty"))
        return

    lines = [at(lang, "roster_header", count=len(rows) + len(extra))]
    n = 0
    for r in rows:
        n += 1
        who = html.escape(r["title"] or str(r["chat_id"]))
        handle = f" @{html.escape(r['username'])}" if r["username"] else ""
        kind = " 👥" if (r["chat_type"] or "") not in ("private", "") else ""
        lines.append(
            f"{n}. <b>{who}</b>{handle}{kind}\n"
            f"    <code>{r['chat_id']}</code> · {_when(r['added_at'], lang, st.timezone)}"
        )
    for chat_id in extra:
        n += 1
        lines.append(f"{n}. <code>{chat_id}</code> · .env")
    await _reply(update, "\n".join(lines), parse_mode=ParseMode.HTML)


async def open_invites(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/invites — codes minted but not yet used."""
    st = _settings(context)
    store = _storage(context)
    lang = _alang(update, context)
    if await _deny_non_owner(update, context, lang):
        return

    rows = store.list_open_invites()
    if not rows:
        await _reply(update, at(lang, "invites_empty"))
        return
    lines = [at(lang, "invites_header", count=len(rows))]
    for r in rows:
        note = f" — {html.escape(r['note'])}" if r["note"] else ""
        lines.append(
            f"<code>{r['code']}</code>{note}\n"
            f"    ⏳ {_when(r['expires_at'], lang, st.timezone)}"
        )
    await _reply(update, "\n".join(lines), parse_mode=ParseMode.HTML)


async def revoke(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/revoke <chat id | @username | code> — remove a recruiter or invite."""
    st = _settings(context)
    store = _storage(context)
    lang = _alang(update, context)
    if await _deny_non_owner(update, context, lang):
        return

    args = context.args or []
    if not args:
        await _reply(update, at(lang, "revoke_usage"), parse_mode=ParseMode.HTML)
        return
    needle = args[0]

    # An unused invite code can be cancelled the same way.
    code = normalize_code(needle)
    if code and store.revoke_invite(code):
        log.info("Invite %s revoked", code)
        await _reply(update, at(lang, "revoked_ok", who=code))
        return

    row = store.find_recruiter(needle)
    if row is None:
        if needle.lstrip("-").isdigit() and int(needle) in st.recruiter_chat_ids:
            await _reply(
                update,
                f"<code>{html.escape(needle)}</code> comes from "
                "RECRUITER_CHAT_IDS in the bot's .env — remove it there and "
                "restart the bot.",
                parse_mode=ParseMode.HTML,
            )
            return
        await _reply(update, at(lang, "revoke_missing"))
        return

    store.remove_recruiter(row["chat_id"])
    who = row["title"] or str(row["chat_id"])
    log.info("Recruiter chat %s revoked", row["chat_id"])
    await _reply(update, at(lang, "revoked_ok", who=html.escape(who)))


async def leave(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/leave — this chat opts out of receiving CVs."""
    store = _storage(context)
    chat = update.effective_chat
    assert chat is not None
    lang = _alang(update, context)
    removed = store.remove_recruiter(chat.id)
    await _reply(update, at(lang, "left_ok" if removed else "not_member"))


async def admin_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = _alang(update, context)
    if await _deny_non_owner(update, context, lang):
        return
    await _reply(update, at(lang, "owner_help"), parse_mode=ParseMode.HTML)


async def whoami(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    user = update.effective_user
    assert chat is not None
    await _reply(
        update,
        f"Chat id: <code>{chat.id}</code>\n"
        f"Your user id: <code>{user.id if user else '—'}</code>",
        parse_mode=ParseMode.HTML,
    )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    store = _storage(context)
    chat = update.effective_chat
    user = update.effective_user
    assert chat is not None
    if chat.id not in _recruiter_targets(context) and not _is_owner(
        context, user.id if user else None
    ):
        return  # silently ignore for everyone else
    s = store.stats()
    await _reply(
        update,
        "📊 <b>Stats</b>\n"
        f"Candidates: {s['candidates']}\n"
        f"With phone: {s['with_phone']}\n"
        f"CVs forwarded: {s['accepted']}\n"
        f"Rejected uploads: {s['rejected']}\n"
        f"Recruiter chats: {s['recruiters']}",
        parse_mode=ParseMode.HTML,
    )


# ------------------------------------------------------------------- failures

async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.exception("Handler error", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            lang = _lang_for(update, context)
            await update.effective_message.reply_text(t(lang, "error"))
        except Exception:  # never let the error handler raise
            pass
