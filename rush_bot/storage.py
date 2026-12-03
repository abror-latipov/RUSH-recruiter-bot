"""SQLite persistence: candidate phone numbers, recruiter chats, audit log."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS candidates (
    user_id        INTEGER PRIMARY KEY,
    phone          TEXT,
    lang           TEXT,
    full_name      TEXT,
    username       TEXT,
    awaiting_phone INTEGER NOT NULL DEFAULT 0,
    created_at     INTEGER NOT NULL,
    updated_at     INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS recruiters (
    chat_id     INTEGER PRIMARY KEY,
    title       TEXT,
    added_at    INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS submissions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    phone      TEXT,
    file_name  TEXT,
    file_id    TEXT,
    mime       TEXT,
    size       INTEGER,
    accepted   INTEGER NOT NULL,
    reason     TEXT,
    created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_submissions_user
    ON submissions(user_id, created_at);
"""


class Storage:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.executescript(SCHEMA)
        self._db.commit()

    def close(self) -> None:
        self._db.close()

    # ---------------------------------------------------------- candidates
    def get_candidate(self, user_id: int) -> sqlite3.Row | None:
        cur = self._db.execute(
            "SELECT * FROM candidates WHERE user_id = ?", (user_id,)
        )
        return cur.fetchone()

    def upsert_candidate(
        self,
        user_id: int,
        *,
        full_name: str | None = None,
        username: str | None = None,
        lang: str | None = None,
        phone: str | None = None,
        awaiting_phone: bool | None = None,
    ) -> None:
        now = int(time.time())
        existing = self.get_candidate(user_id)
        if existing is None:
            self._db.execute(
                "INSERT INTO candidates "
                "(user_id, phone, lang, full_name, username, awaiting_phone,"
                " created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)",
                (
                    user_id,
                    phone,
                    lang,
                    full_name,
                    username,
                    1 if awaiting_phone else 0,
                    now,
                    now,
                ),
            )
        else:
            self._db.execute(
                "UPDATE candidates SET "
                "phone = COALESCE(?, phone), "
                "lang = COALESCE(?, lang), "
                "full_name = COALESCE(?, full_name), "
                "username = COALESCE(?, username), "
                "awaiting_phone = COALESCE(?, awaiting_phone), "
                "updated_at = ? WHERE user_id = ?",
                (
                    phone,
                    lang,
                    full_name,
                    username,
                    None if awaiting_phone is None else int(awaiting_phone),
                    now,
                    user_id,
                ),
            )
        self._db.commit()

    def get_phone(self, user_id: int) -> str | None:
        row = self.get_candidate(user_id)
        return row["phone"] if row else None

    # ---------------------------------------------------------- recruiters
    def add_recruiter(self, chat_id: int, title: str | None) -> bool:
        """Returns True if newly added, False if already registered."""
        if self._db.execute(
            "SELECT 1 FROM recruiters WHERE chat_id = ?", (chat_id,)
        ).fetchone():
            return False
        self._db.execute(
            "INSERT INTO recruiters (chat_id, title, added_at) VALUES (?,?,?)",
            (chat_id, title, int(time.time())),
        )
        self._db.commit()
        return True

    def remove_recruiter(self, chat_id: int) -> bool:
        cur = self._db.execute(
            "DELETE FROM recruiters WHERE chat_id = ?", (chat_id,)
        )
        self._db.commit()
        return cur.rowcount > 0

    def recruiter_chat_ids(self) -> list[int]:
        return [
            r["chat_id"]
            for r in self._db.execute(
                "SELECT chat_id FROM recruiters ORDER BY added_at"
            )
        ]

    # --------------------------------------------------------- submissions
    def log_submission(
        self,
        user_id: int,
        *,
        phone: str | None,
        file_name: str | None,
        file_id: str | None,
        mime: str | None,
        size: int | None,
        accepted: bool,
        reason: str | None = None,
    ) -> None:
        self._db.execute(
            "INSERT INTO submissions "
            "(user_id, phone, file_name, file_id, mime, size, accepted,"
            " reason, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
            (
                user_id,
                phone,
                file_name,
                file_id,
                mime,
                size,
                int(accepted),
                reason,
                int(time.time()),
            ),
        )
        self._db.commit()

    def stats(self) -> dict[str, int]:
        def one(sql: str) -> int:
            row = self._db.execute(sql).fetchone()
            return int(row[0]) if row and row[0] is not None else 0

        return {
            "candidates": one("SELECT COUNT(*) FROM candidates"),
            "with_phone": one(
                "SELECT COUNT(*) FROM candidates WHERE phone IS NOT NULL"
            ),
            "accepted": one("SELECT COUNT(*) FROM submissions WHERE accepted = 1"),
            "rejected": one("SELECT COUNT(*) FROM submissions WHERE accepted = 0"),
            "recruiters": one("SELECT COUNT(*) FROM recruiters"),
        }
