"""Pure, testable rules: which files pass, and what counts as a phone number."""

from __future__ import annotations

import re
from pathlib import PurePosixPath

# Canonical MIME types for the formats we accept, so a file whose name has no
# extension still passes when Telegram reports a sane MIME type.
MIME_BY_EXT: dict[str, tuple[str, ...]] = {
    ".pdf": ("application/pdf", "application/x-pdf"),
    ".docx": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ),
    ".doc": ("application/msword",),
    ".rtf": ("application/rtf", "text/rtf"),
    ".odt": ("application/vnd.oasis.opendocument.text",),
    ".txt": ("text/plain",),
}

# First bytes of a valid file of each accepted type. Used only when
# VERIFY_CONTENT is on, to catch a renamed executable before the recruiter
# ever sees it.
MAGIC_BY_EXT: dict[str, tuple[bytes, ...]] = {
    ".pdf": (b"%PDF-",),
    ".docx": (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
    ".doc": (b"\xd0\xcf\x11\xe0",),
    ".odt": (b"PK\x03\x04",),
    ".rtf": (b"{\\rtf",),
}


def extension_of(file_name: str | None) -> str:
    """Lowercase final extension of a file name ('' when there is none)."""
    if not file_name:
        return ""
    # PurePosixPath keeps this safe against paths/backslashes in the name.
    name = file_name.replace("\\", "/").strip()
    return PurePosixPath(name).suffix.lower()


def is_accepted_document(
    file_name: str | None,
    mime_type: str | None,
    accepted_extensions: tuple[str, ...],
) -> bool:
    """True when the document looks like one of the accepted formats.

    A matching extension is enough; so is a matching MIME type, since some
    clients send a correct MIME type with a nameless or extensionless file.
    """
    ext = extension_of(file_name)
    if ext in accepted_extensions:
        return True

    if not mime_type:
        return False
    mime = mime_type.split(";")[0].strip().lower()
    accepted_mimes = {
        m for e in accepted_extensions for m in MIME_BY_EXT.get(e, ())
    }
    # Only trust the MIME type when the name carries no extension at all, or
    # the extension is a generic one. A file called "cv.exe" sent with MIME
    # application/pdf must not pass.
    if ext in ("", ".bin", ".dat", ".tmp", ".download"):
        return mime in accepted_mimes
    return False


def content_matches_extension(head: bytes, file_name: str | None) -> bool:
    """True when the first bytes match what the extension promises.

    Unknown extensions pass (nothing to check against).
    """
    ext = extension_of(file_name)
    magics = MAGIC_BY_EXT.get(ext)
    if not magics:
        return True
    return any(head.startswith(m) for m in magics)


# --------------------------------------------------------------- phone numbers

_PHONE_ALLOWED = re.compile(r"^[\s\d+()\-./]+$")
_DIGITS = re.compile(r"\d")


def normalize_phone(raw: str | None) -> str | None:
    """Return a tidy '+<digits>' phone number, or None if it isn't one.

    Deliberately permissive about separators and strict about length, so a
    pasted CV paragraph can never be mistaken for a phone number.
    """
    if not raw:
        return None
    text = raw.strip()
    if len(text) > 32 or not _PHONE_ALLOWED.match(text):
        return None
    digits = "".join(_DIGITS.findall(text))
    if not 7 <= len(digits) <= 15:  # E.164 allows up to 15 digits
        return None
    if text.lstrip().startswith("+") or len(digits) >= 11:
        return "+" + digits
    return digits


def looks_like_phone(raw: str | None) -> bool:
    return normalize_phone(raw) is not None
