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

CREATE TABLE IF NOT EXISTS owners (
    user_id   INTEGER PRIMARY KEY,
    name      TEXT,
    added_at  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS invites (
    code        TEXT PRIMARY KEY,
    note        TEXT,
    created_by  INTEGER NOT NULL,
    created_at  INTEGER NOT NULL,
    expires_at  INTEGER,
    used_by     INTEGER,
    used_name   TEXT,
    used_at     INTEGER,
    revoked_at  INTEGER
);

CREATE TABLE IF NOT EXISTS redeem_attempts (
    user_id    INTEGER NOT NULL,
    created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_attempts_user
    ON redeem_attempts(user_id, created_at);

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


#: Columns added to `recruiters` after the first release, applied on open so
#: an existing database upgrades in place.
MIGRATIONS: tuple[tuple[str, str], ...] = (
    ("recruiters", "user_id INTEGER"),
    ("recruiters", "username TEXT"),
    ("recruiters", "chat_type TEXT"),
    ("recruiters", "invited_by INTEGER"),
    ("recruiters", "invite_code TEXT"),
)


class Storage:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.executescript(SCHEMA)
        self._migrate()
        self._db.commit()

    def _migrate(self) -> None:
        for table, column in MIGRATIONS:
            name = column.split()[0]
            existing = {
                r["name"]
                for r in self._db.execute(f"PRAGMA table_info({table})")
            }
            if name not in existing:
                self._db.execute(f"ALTER TABLE {table} ADD COLUMN {column}")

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

    # -------------------------------------------------------------- owners
    def is_owner(self, user_id: int) -> bool:
        return (
            self._db.execute(
                "SELECT 1 FROM owners WHERE user_id = ?", (user_id,)
            ).fetchone()
            is not None
        )

    def add_owner(self, user_id: int, name: str | None) -> bool:
        if self.is_owner(user_id):
            return False
        self._db.execute(
            "INSERT INTO owners (user_id, name, added_at) VALUES (?,?,?)",
            (user_id, name, int(time.time())),
        )
        self._db.commit()
        return True

    def owner_count(self) -> int:
        row = self._db.execute("SELECT COUNT(*) FROM owners").fetchone()
        return int(row[0]) if row else 0

    def list_owners(self) -> list[sqlite3.Row]:
        return list(self._db.execute("SELECT * FROM owners ORDER BY added_at"))

    # ------------------------------------------------------------- invites
    def create_invite(
        self,
        code: str,
        *,
        created_by: int,
        note: str | None = None,
        expires_at: int | None = None,
    ) -> None:
        self._db.execute(
            "INSERT INTO invites (code, note, created_by, created_at, expires_at)"
            " VALUES (?,?,?,?,?)",
            (code, note, created_by, int(time.time()), expires_at),
        )
        self._db.commit()

    def get_invite(self, code: str) -> sqlite3.Row | None:
        return self._db.execute(
            "SELECT * FROM invites WHERE code = ?", (code,)
        ).fetchone()

    def mark_invite_used(self, code: str, user_id: int, name: str | None) -> None:
        self._db.execute(
            "UPDATE invites SET used_by = ?, used_name = ?, used_at = ?"
            " WHERE code = ?",
            (user_id, name, int(time.time()), code),
        )
        self._db.commit()

    def revoke_invite(self, code: str) -> bool:
        cur = self._db.execute(
            "UPDATE invites SET revoked_at = ? WHERE code = ?"
            " AND used_at IS NULL AND revoked_at IS NULL",
            (int(time.time()), code),
        )
        self._db.commit()
        return cur.rowcount > 0

    def list_open_invites(self) -> list[sqlite3.Row]:
        return list(
            self._db.execute(
                "SELECT * FROM invites WHERE used_at IS NULL"
                " AND revoked_at IS NULL ORDER BY created_at"
            )
        )

    # ----------------------------------------------- redemption throttling
    def log_redeem_attempt(self, user_id: int) -> None:
        self._db.execute(
            "INSERT INTO redeem_attempts (user_id, created_at) VALUES (?,?)",
            (user_id, int(time.time())),
        )
        self._db.commit()

    def recent_redeem_attempts(self, user_id: int, within_seconds: int) -> int:
        row = self._db.execute(
            "SELECT COUNT(*) FROM redeem_attempts"
            " WHERE user_id = ? AND created_at > ?",
            (user_id, int(time.time()) - within_seconds),
        ).fetchone()
        return int(row[0]) if row else 0

    def clear_redeem_attempts(self, user_id: int) -> None:
        self._db.execute(
            "DELETE FROM redeem_attempts WHERE user_id = ?", (user_id,)
        )
        self._db.commit()

    # ---------------------------------------------------------- recruiters
    def add_recruiter(
        self,
        chat_id: int,
        title: str | None,
        *,
        user_id: int | None = None,
        username: str | None = None,
        chat_type: str | None = None,
        invited_by: int | None = None,
        invite_code: str | None = None,
    ) -> bool:
        """Returns True if newly added, False if already registered."""
        if self._db.execute(
            "SELECT 1 FROM recruiters WHERE chat_id = ?", (chat_id,)
        ).fetchone():
            return False
        self._db.execute(
            "INSERT INTO recruiters (chat_id, title, added_at, user_id,"
            " username, chat_type, invited_by, invite_code)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (
                chat_id,
                title,
                int(time.time()),
                user_id,
                username,
                chat_type,
                invited_by,
                invite_code,
            ),
        )
        self._db.commit()
        return True

    def list_recruiters(self) -> list[sqlite3.Row]:
        return list(self._db.execute("SELECT * FROM recruiters ORDER BY added_at"))

    def find_recruiter(self, needle: str) -> sqlite3.Row | None:
        """Look a recruiter up by chat id, user id or @username."""
        needle = needle.strip()
        if needle.lstrip("-").isdigit():
            value = int(needle)
            return self._db.execute(
                "SELECT * FROM recruiters WHERE chat_id = ? OR user_id = ?",
                (value, value),
            ).fetchone()
        return self._db.execute(
            "SELECT * FROM recruiters WHERE lower(username) = ?",
            (needle.lstrip("@").lower(),),
        ).fetchone()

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
