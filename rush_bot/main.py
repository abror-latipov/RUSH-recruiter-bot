"""Entry point: wire handlers onto the Telegram application and run it."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from telegram import BotCommand, BotCommandScopeChat
from telegram.error import TelegramError
from telegram.ext import (
    AIORateLimiter,
    Application,
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    PicklePersistence,
    filters,
)

from . import handlers
from .config import Settings, load_settings
from .storage import Storage

log = logging.getLogger("rush_bot")

PRIVATE = filters.ChatType.PRIVATE


def build_application(settings: Settings) -> Application:
    persistence = PicklePersistence(
        filepath=settings.db_path.with_suffix(".state"),
        update_interval=30,
    )
    app = (
        ApplicationBuilder()
        .token(settings.bot_token)
        .persistence(persistence)
        .rate_limiter(AIORateLimiter())
        .post_init(_post_init)
        .post_shutdown(_post_shutdown)
        .build()
    )

    app.bot_data["settings"] = settings
    app.bot_data["storage"] = Storage(settings.db_path)

    # Recruiter / owner commands work in any chat, including groups.
    app.add_handler(CommandHandler("claim", handlers.claim))
    app.add_handler(CommandHandler("invite", handlers.invite))
    app.add_handler(CommandHandler("join", handlers.join))
    app.add_handler(CommandHandler("recruiters", handlers.recruiters))
    app.add_handler(CommandHandler("invites", handlers.open_invites))
    app.add_handler(CommandHandler("revoke", handlers.revoke))
    app.add_handler(CommandHandler("leave", handlers.leave))
    app.add_handler(CommandHandler("admin", handlers.admin_help))
    app.add_handler(CommandHandler("whoami", handlers.whoami))
    app.add_handler(CommandHandler("stats", handlers.stats))

    # Candidate flow — private chats only.
    app.add_handler(CommandHandler("start", handlers.start, filters=PRIVATE))
    app.add_handler(CommandHandler("help", handlers.help_command, filters=PRIVATE))
    app.add_handler(CommandHandler("phone", handlers.phone_command, filters=PRIVATE))
    app.add_handler(MessageHandler(PRIVATE & filters.CONTACT, handlers.contact_received))
    app.add_handler(
        MessageHandler(PRIVATE & filters.Document.ALL, handlers.document_received)
    )
    app.add_handler(
        MessageHandler(
            PRIVATE
            & (
                filters.PHOTO
                | filters.VIDEO
                | filters.VIDEO_NOTE
                | filters.AUDIO
                | filters.VOICE
                | filters.Sticker.ALL
                | filters.ANIMATION
                | filters.LOCATION
            ),
            handlers.wrong_media,
        )
    )
    app.add_handler(
        MessageHandler(PRIVATE & filters.TEXT & ~filters.COMMAND, handlers.text_received)
    )

    app.add_error_handler(handlers.on_error)
    return app


async def _post_init(app: Application) -> None:
    me = await app.bot.get_me()
    app.bot_data["bot_username"] = me.username
    settings: Settings = app.bot_data["settings"]
    await app.bot.set_my_commands(
        [
            BotCommand("start", "Start / restart the application"),
            BotCommand("phone", "Change your phone number"),
            BotCommand("help", "How to send your CV"),
        ]
    )
    # Owners get the admin commands in their own Telegram menu; candidates
    # only ever see the three above.
    store_for_menu = app.bot_data["storage"]
    owner_ids = set(settings.owner_ids) | {
        r["user_id"] for r in store_for_menu.list_owners()
    }
    for owner_id in owner_ids:
        try:
            await app.bot.set_my_commands(
                [
                    BotCommand("invite", "Invite a recruiter"),
                    BotCommand("recruiters", "Who receives CVs"),
                    BotCommand("invites", "Unused invite codes"),
                    BotCommand("revoke", "Remove a recruiter"),
                    BotCommand("stats", "Numbers so far"),
                    BotCommand("admin", "Owner commands"),
                ],
                scope=BotCommandScopeChat(chat_id=owner_id),
            )
        except TelegramError as exc:
            log.debug("Could not set owner menu for %s: %s", owner_id, exc)

    targets = list(settings.recruiter_chat_ids) + app.bot_data[
        "storage"
    ].recruiter_chat_ids()
    log.info("Running as @%s (id %s)", me.username, me.id)
    log.info("Accepting: %s | max %s MB", settings.accepted_label, settings.max_file_mb)
    if targets:
        log.info("Recruiter chats: %s", ", ".join(str(t) for t in sorted(set(targets))))
    else:
        log.warning("No recruiter chat yet — see the owner setup steps below.")

    store = app.bot_data["storage"]
    if not settings.owner_ids and not store.owner_count():
        if settings.admin_secret:
            log.warning(
                "No owner yet. Open the bot in Telegram and send: /claim %s",
                settings.admin_secret,
            )
        else:
            log.warning(
                "No owner and no ADMIN_SECRET. Set ADMIN_SECRET in .env (then "
                "send /claim <secret>), or put your Telegram user id in OWNER_IDS."
            )
    else:
        log.info(
            "Owners: %s",
            ", ".join(
                str(o)
                for o in sorted(
                    set(settings.owner_ids)
                    | {r["user_id"] for r in store.list_owners()}
                )
            ),
        )


async def _post_shutdown(app: Application) -> None:
    storage: Storage = app.bot_data.get("storage")
    if storage:
        storage.close()


def main() -> None:
    settings = load_settings()
    logging.basicConfig(
        format="%(asctime)s %(levelname)-8s %(name)s | %(message)s",
        level=getattr(logging, settings.log_level, logging.INFO),
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)

    Path(settings.db_path).parent.mkdir(parents=True, exist_ok=True)
    _warn_about_ephemeral_storage(settings)
    app = build_application(settings)

    if settings.use_webhook:
        log.info("Starting webhook on port %s → %s", settings.port, settings.webhook_url)
        app.run_webhook(
            listen="0.0.0.0",
            port=settings.port,
            url_path=settings.webhook_path,
            webhook_url=settings.full_webhook_url,
            secret_token=settings.webhook_secret,
            drop_pending_updates=True,
        )
    else:
        log.info("Starting long polling…")
        app.run_polling(drop_pending_updates=True)


def _warn_about_ephemeral_storage(settings: Settings) -> None:
    """Loud warning when the database would vanish on the next deploy.

    On Railway, Render, Heroku and friends the container filesystem is reset
    every restart. Without a mounted volume the bot would silently lose its
    owner, its recruiters and every stored phone number — and nobody would
    notice until CVs stopped arriving.
    """
    platform = next(
        (
            name
            for name, var in (
                ("Railway", "RAILWAY_ENVIRONMENT"),
                ("Render", "RENDER"),
                ("Heroku", "DYNO"),
                ("Fly.io", "FLY_APP_NAME"),
            )
            if os.environ.get(var)
        ),
        None,
    )
    if not platform:
        return

    db_dir = Path(settings.db_path).resolve().parent
    mounts = {
        m.strip()
        for m in os.environ.get("RAILWAY_VOLUME_MOUNT_PATH", "").split(",")
        if m.strip()
    }
    on_volume = any(
        db_dir == Path(m).resolve() or Path(m).resolve() in db_dir.parents
        for m in mounts
    )
    if on_volume:
        log.info("Database on persistent volume: %s", db_dir)
        return

    log.warning(
        "%s detected and DB_PATH (%s) is NOT on a persistent volume. "
        "Owners, recruiters and candidate phone numbers will be WIPED on the "
        "next deploy or restart. Attach a volume and set DB_PATH inside it. "
        "As a stopgap, set OWNER_IDS and RECRUITER_CHAT_IDS in the environment "
        "so access survives a reset.",
        platform,
        settings.db_path,
    )


if __name__ == "__main__":
    main()
