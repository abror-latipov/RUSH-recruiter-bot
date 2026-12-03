"""Configuration, loaded from environment variables / .env file."""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    """Minimal .env loader: KEY=VALUE lines, # comments, optional quotes.

    Existing environment variables always win, so a real environment (systemd,
    Docker, a PaaS dashboard) overrides the file.
    """
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        key, sep, value = line.partition("=")
        if not sep:
            continue
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _split_ids(raw: str) -> list[int]:
    out: list[int] = []
    for chunk in raw.replace(";", ",").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        try:
            out.append(int(chunk))
        except ValueError:
            raise SystemExit(
                f"Invalid id in RECRUITER_CHAT_IDS/OWNER_IDS: {chunk!r} "
                "(must be a number, e.g. 123456789 or -1001234567890)"
            )
    return out


@dataclass(frozen=True)
class Settings:
    bot_token: str
    recruiter_chat_ids: list[int] = field(default_factory=list)
    owner_ids: list[int] = field(default_factory=list)
    admin_secret: str = ""
    invite_ttl_hours: int = 168  # 7 days
    max_code_attempts: int = 5
    code_attempt_window_minutes: int = 30
    db_path: Path = Path("data/bot.sqlite3")
    default_lang: str = "en"
    timezone: str = "Asia/Tashkent"
    accepted_extensions: tuple[str, ...] = (".pdf", ".docx")
    max_file_mb: int = 20
    require_phone: bool = True
    verify_content: bool = True
    log_level: str = "INFO"

    # Webhook mode. Empty webhook_url means long polling.
    webhook_url: str = ""
    webhook_secret: str = ""
    port: int = 8080

    @property
    def accepted_label(self) -> str:
        return " / ".join(e.lstrip(".").upper() for e in self.accepted_extensions)

    @property
    def use_webhook(self) -> bool:
        return bool(self.webhook_url)

    @property
    def webhook_path(self) -> str:
        """Unguessable URL path, derived from the token so it stays stable."""
        digest = hashlib.sha256(self.bot_token.encode()).hexdigest()
        return f"tg/{digest[:32]}"

    @property
    def full_webhook_url(self) -> str:
        return f"{self.webhook_url.rstrip('/')}/{self.webhook_path}"


def _resolve_webhook_url() -> str:
    """Where Telegram should POST updates.

    WEBHOOK_URL wins. Otherwise, on a platform that advertises a public domain
    (Railway, Render), use it — so a deployment needs no extra configuration.
    USE_WEBHOOK=false forces long polling either way.
    """
    mode = os.environ.get("USE_WEBHOOK", "auto").strip().lower()
    if mode in {"0", "false", "no", "off"}:
        return ""

    explicit = os.environ.get("WEBHOOK_URL", "").strip()
    if explicit:
        return explicit if "://" in explicit else f"https://{explicit}"

    for var in ("RAILWAY_PUBLIC_DOMAIN", "RENDER_EXTERNAL_HOSTNAME"):
        domain = os.environ.get(var, "").strip()
        if domain:
            return domain if "://" in domain else f"https://{domain}"

    return ""


def _derive_webhook_secret(token: str) -> str:
    """Telegram sends this back in a header so we can reject forged requests.

    Derived from the bot token: stable across restarts, and no extra secret
    for the operator to manage. Telegram allows A-Z a-z 0-9 _ - only.
    """
    explicit = os.environ.get("WEBHOOK_SECRET", "").strip()
    if explicit:
        return explicit
    return hashlib.sha256(f"webhook:{token}".encode()).hexdigest()[:48]


def load_settings(env_file: str | os.PathLike[str] | None = ".env") -> Settings:
    if env_file:
        _load_dotenv(Path(env_file))

    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        # On a hosting platform there is no .env file to copy — the variable
        # has to be set in that platform's own settings.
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
        if platform:
            raise SystemExit(
                f"BOT_TOKEN is not set.\nAdd it in {platform}'s service "
                "variables (paste the @BotFather token bare, with no quotes). "
                "A .env file is not read here."
            )
        raise SystemExit(
            "BOT_TOKEN is not set.\n"
            "Copy .env.example to .env and put your @BotFather token in it."
        )

    exts_raw = os.environ.get("ACCEPTED_EXTENSIONS", ".pdf,.docx")
    exts = tuple(
        ("." + e.strip().lower().lstrip("."))
        for e in exts_raw.split(",")
        if e.strip()
    ) or (".pdf", ".docx")

    return Settings(
        bot_token=token,
        recruiter_chat_ids=_split_ids(os.environ.get("RECRUITER_CHAT_IDS", "")),
        owner_ids=_split_ids(os.environ.get("OWNER_IDS", "")),
        admin_secret=os.environ.get("ADMIN_SECRET", "").strip(),
        invite_ttl_hours=int(os.environ.get("INVITE_TTL_HOURS", "168") or 168),
        max_code_attempts=int(os.environ.get("MAX_CODE_ATTEMPTS", "5") or 5),
        code_attempt_window_minutes=int(
            os.environ.get("CODE_ATTEMPT_WINDOW_MINUTES", "30") or 30
        ),
        db_path=Path(os.environ.get("DB_PATH", "data/bot.sqlite3")),
        default_lang=os.environ.get("DEFAULT_LANG", "en").strip().lower() or "en",
        timezone=os.environ.get("TIMEZONE", "Asia/Tashkent").strip() or "UTC",
        accepted_extensions=exts,
        max_file_mb=int(os.environ.get("MAX_FILE_MB", "20") or 20),
        require_phone=os.environ.get("REQUIRE_PHONE", "true").lower()
        not in {"0", "false", "no"},
        verify_content=os.environ.get("VERIFY_CONTENT", "true").lower()
        not in {"0", "false", "no"},
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        webhook_url=_resolve_webhook_url(),
        webhook_secret=_derive_webhook_secret(token),
        port=int(os.environ.get("PORT", "8080") or 8080),
    )
