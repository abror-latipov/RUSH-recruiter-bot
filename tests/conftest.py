"""A tiny fake Telegram layer, so the handler flows can be tested offline."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from rush_bot.config import Settings
from rush_bot.storage import Storage

RECRUITER_CHAT = 555000111


@dataclass
class FakeUser:
    id: int = 42
    full_name: str = "Dilnoza Karimova"
    username: str | None = "dilnoza"
    language_code: str | None = "uz-UZ"


@dataclass
class FakeChat:
    id: int = 42
    type: str = "private"
    title: str | None = None
    full_name: str | None = "Dilnoza Karimova"


@dataclass
class FakeFile:
    content: bytes = b"%PDF-1.7 fake"

    async def download_as_bytearray(self) -> bytearray:
        return bytearray(self.content)


@dataclass
class FakeDocument:
    file_name: str | None = "cv.pdf"
    mime_type: str | None = "application/pdf"
    file_id: str = "FILE_ID_1"
    file_size: int | None = 120_000
    content: bytes = b"%PDF-1.7 fake"

    async def get_file(self) -> FakeFile:
        return FakeFile(self.content)


@dataclass
class FakeContact:
    phone_number: str = "+998901234567"


@dataclass
class FakeMessage:
    text: str | None = None
    caption: str | None = None
    document: FakeDocument | None = None
    contact: FakeContact | None = None
    photo: list[Any] = field(default_factory=list)
    replies: list[dict[str, Any]] = field(default_factory=list)

    async def reply_text(self, text: str, **kwargs: Any) -> None:
        self.replies.append({"text": text, **kwargs})


@dataclass
class FakeUpdate:
    effective_message: FakeMessage
    effective_user: FakeUser = field(default_factory=FakeUser)
    effective_chat: FakeChat = field(default_factory=FakeChat)


class FakeBot:
    def __init__(self) -> None:
        self.sent_documents: list[dict[str, Any]] = []
        self.fail_chats: set[int] = set()

    async def send_document(self, **kwargs: Any) -> None:
        from telegram.error import TelegramError

        if kwargs.get("chat_id") in self.fail_chats:
            raise TelegramError("chat not found")
        self.sent_documents.append(kwargs)


class FakeApplication:
    def __init__(self, bot_data: dict[str, Any]) -> None:
        self.bot_data = bot_data


class FakeContext:
    def __init__(self, settings: Settings, storage: Storage, bot: FakeBot) -> None:
        self.application = FakeApplication(
            {
                "settings": settings,
                "storage": storage,
                "bot_username": "rush_recruiter_bot",
            }
        )
        self.bot = bot
        self.user_data: dict[str, Any] = {}
        self.args: list[str] = []
        self.error: BaseException | None = None


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        bot_token="test:token",
        recruiter_chat_ids=[RECRUITER_CHAT],
        admin_secret="s3cret",
        db_path=tmp_path / "test.sqlite3",
        default_lang="en",
        timezone="Asia/Tashkent",
        accepted_extensions=(".pdf", ".docx"),
        max_file_mb=20,
        require_phone=True,
        verify_content=False,
    )


@pytest.fixture
def storage(settings: Settings) -> Storage:
    store = Storage(settings.db_path)
    yield store
    store.close()


@pytest.fixture
def bot() -> FakeBot:
    return FakeBot()


@pytest.fixture
def context(settings: Settings, storage: Storage, bot: FakeBot) -> FakeContext:
    return FakeContext(settings, storage, bot)
