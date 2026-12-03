"""Entry point: wire handlers onto the Telegram application and run it."""

from __future__ import annotations

import logging
from pathlib import Path

from telegram import BotCommand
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

    # Recruiter / admin commands work in any chat, including groups.
    app.add_handler(CommandHandler("register", handlers.register))
    app.add_handler(CommandHandler("unregister", handlers.unregister))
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
    settings: Settings = app.bot_data["settings"]
    await app.bot.set_my_commands(
        [
            BotCommand("start", "Start / restart the application"),
            BotCommand("phone", "Change your phone number"),
            BotCommand("help", "How to send your CV"),
        ]
    )
    targets = list(settings.recruiter_chat_ids) + app.bot_data[
        "storage"
    ].recruiter_chat_ids()
    log.info("Running as @%s (id %s)", me.username, me.id)
    log.info("Accepting: %s | max %s MB", settings.accepted_label, settings.max_file_mb)
    if targets:
        log.info("Recruiter chats: %s", ", ".join(str(t) for t in sorted(set(targets))))
    else:
        log.warning(
            "No recruiter chat yet! Have the recruiter open the bot (or add it to "
            "your hiring group) and send: /register <ADMIN_SECRET>"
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
    app = build_application(settings)
    log.info("Starting long polling…")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
