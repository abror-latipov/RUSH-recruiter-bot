"""Configuration, loaded from environment variables / .env file."""

from __future__ import annotations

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

    @property
    def accepted_label(self) -> str:
        return " / ".join(e.lstrip(".").upper() for e in self.accepted_extensions)


def load_settings(env_file: str | os.PathLike[str] | None = ".env") -> Settings:
    if env_file:
        _load_dotenv(Path(env_file))

    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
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
    )
