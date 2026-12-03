"""Invite codes: generation and parsing. Pure functions, no I/O."""

from __future__ import annotations

import re
import secrets

PREFIX = "RR"

# No 0/O/1/I/L — these get misread and mistyped when a code is sent by hand.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
BODY_LEN = 8

# 31**8 ≈ 8.5e11 codes, so guessing one is hopeless even before throttling.
_BODY_RE = re.compile(rf"^[{ALPHABET}]{{{BODY_LEN}}}$")
_STRIP_RE = re.compile(r"[\s\-_]+")


def new_code() -> str:
    """A fresh code in canonical form, e.g. 'RR-7F3K-9QD2'."""
    body = "".join(secrets.choice(ALPHABET) for _ in range(BODY_LEN))
    return format_code(body)


def format_code(body: str) -> str:
    body = body.upper()
    return f"{PREFIX}-{body[:4]}-{body[4:]}"


def normalize_code(raw: str | None) -> str | None:
    """Canonicalise anything a human might paste, or None if it isn't a code.

    Accepts lower case, missing dashes, a missing 'RR' prefix, and the
    'join_RR-...' payload form that arrives from a deep link.
    """
    if not raw:
        return None
    text = raw.strip()
    if text.lower().startswith("join_"):
        text = text[5:]
    if text.lower().startswith("/join"):
        text = text[5:].strip()
    text = _STRIP_RE.sub("", text).upper()
    if text.startswith(PREFIX):
        text = text[len(PREFIX) :]
    if not _BODY_RE.match(text):
        return None
    return format_code(text)


def looks_like_code(raw: str | None) -> bool:
    return normalize_code(raw) is not None


def deep_link(bot_username: str | None, code: str) -> str | None:
    """A t.me link that redeems `code` when opened. None without a username."""
    if not bot_username:
        return None
    return f"https://t.me/{bot_username.lstrip('@')}?start=join_{code}"
