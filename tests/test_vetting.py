import pytest

from rush_bot.vetting import (
    content_matches_extension,
    extension_of,
    is_accepted_document,
    normalize_phone,
)

ACCEPTED = (".pdf", ".docx")

PDF_MIME = "application/pdf"
DOCX_MIME = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


@pytest.mark.parametrize(
    "name,expected",
    [
        ("cv.pdf", ".pdf"),
        ("CV.PDF", ".pdf"),
        ("my resume.docx", ".docx"),
        ("archive.tar.gz", ".gz"),
        ("noext", ""),
        (None, ""),
        ("C:\\Users\\me\\cv.pdf", ".pdf"),
    ],
)
def test_extension_of(name, expected):
    assert extension_of(name) == expected


@pytest.mark.parametrize(
    "name,mime",
    [
        ("cv.pdf", PDF_MIME),
        ("CV.PDF", PDF_MIME),
        ("resume.docx", DOCX_MIME),
        ("resume.docx", "application/octet-stream"),  # sloppy client MIME
        ("resume.pdf", None),                          # no MIME at all
        ("", PDF_MIME),                                # nameless but honest
        ("document", DOCX_MIME),                       # no extension
    ],
)
def test_accepts_good_documents(name, mime):
    assert is_accepted_document(name, mime, ACCEPTED) is True


@pytest.mark.parametrize(
    "name,mime",
    [
        ("cv.doc", "application/msword"),       # old Word, not accepted
        ("cv.rtf", "application/rtf"),
        ("cv.odt", "application/vnd.oasis.opendocument.text"),
        ("cv.txt", "text/plain"),
        ("cv.jpg", "image/jpeg"),
        ("cv.png", "image/png"),
        ("cv.zip", "application/zip"),
        ("cv.pages", None),
        ("resume.exe", PDF_MIME),               # lying MIME must not win
        ("resume.pdf.exe", PDF_MIME),           # double extension
        ("", None),
        (None, None),
    ],
)
def test_rejects_bad_documents(name, mime):
    assert is_accepted_document(name, mime, ACCEPTED) is False


def test_accepted_extensions_are_configurable():
    assert is_accepted_document("cv.doc", None, (".pdf", ".docx", ".doc")) is True
    assert is_accepted_document("cv.docx", None, (".pdf",)) is False


@pytest.mark.parametrize(
    "head,name,ok",
    [
        (b"%PDF-1.7", "cv.pdf", True),
        (b"PK\x03\x04", "cv.docx", True),
        (b"MZ\x90\x00", "cv.pdf", False),      # Windows executable
        (b"\x7fELF", "cv.pdf", False),         # Linux executable
        (b"PK\x03\x04", "cv.pdf", False),      # zip renamed to .pdf
        (b"%PDF-1.4", "cv.docx", False),
        (b"anything", "cv.xyz", True),         # unknown ext: nothing to check
    ],
)
def test_content_matches_extension(head, name, ok):
    assert content_matches_extension(head, name) is ok


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("+998901234567", "+998901234567"),
        ("+998 90 123 45 67", "+998901234567"),
        ("998901234567", "+998901234567"),
        ("+1 (555) 010-9999", "+15550109999"),
        ("90-123-45-67", "901234567"),
        ("  +44 7700 900123  ", "+447700900123"),
    ],
)
def test_normalize_phone_accepts(raw, expected):
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "",
        "hello",
        "12345",                       # too few digits
        "1234567890123456789",         # too many digits
        "my number is 901234567",      # letters mixed in
        "Senior Python developer, 5 years experience, Tashkent",
        "+998 90 123 45 67 and also +998 90 765 43 21",  # too long overall
    ],
)
def test_normalize_phone_rejects(raw):
    assert normalize_phone(raw) is None
