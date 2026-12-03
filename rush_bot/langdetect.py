"""Tiny dependency-free language detector.

Purpose: pick which translation to answer a candidate in. It only has to tell
apart the handful of languages we actually have messages for, so it uses
script ranges + distinctive letters + short stopword lists instead of a real
statistical model. Returns None when it is not reasonably sure, and the caller
falls back to the Telegram client language of the user.
"""

from __future__ import annotations

import re
import unicodedata

SUPPORTED = (
    "en", "ru", "uz", "kk", "ky", "tg", "tr", "az", "uk",
    "ar", "fa", "es", "fr", "de", "zh", "hi", "ko",
)

# --- script detection ------------------------------------------------------

_SCRIPT_RANGES = (
    ("hangul", ((0x1100, 0x11FF), (0x3130, 0x318F), (0xAC00, 0xD7AF))),
    ("han", ((0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF))),
    ("kana", ((0x3040, 0x30FF), (0x31F0, 0x31FF))),
    ("devanagari", ((0x0900, 0x097F),)),
    ("arabic", ((0x0600, 0x06FF), (0x0750, 0x077F), (0xFB50, 0xFDFF))),
    ("cyrillic", ((0x0400, 0x04FF), (0x0500, 0x052F)),),
    ("latin", ((0x0041, 0x024F),)),
)


def _script_counts(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ch in text:
        if not ch.isalpha():
            continue
        cp = ord(ch)
        for name, ranges in _SCRIPT_RANGES:
            if any(lo <= cp <= hi for lo, hi in ranges):
                counts[name] = counts.get(name, 0) + 1
                break
    return counts


def _dominant_script(text: str) -> str | None:
    counts = _script_counts(text)
    if not counts:
        return None
    return max(counts, key=lambda k: counts[k])


# --- distinctive letters --------------------------------------------------

# Cyrillic languages, by letters that (near-)only they use.
_CYRILLIC_MARKERS: dict[str, str] = {
    "uk": "їієґ",
    "kk": "әғқңөұүһ",
    "ky": "өүң",
    "tg": "ӣӯҳҷғқ",
}

# Latin-script languages, by letters/sequences typical of them.
_LATIN_MARKERS: dict[str, str] = {
    "uz": "ʻʼ",          # oʻ / gʻ — Uzbek Latin
    "tr": "ışğ",
    "az": "əış",
    "de": "äöüß",
    "es": "ñ¿¡",
    "fr": "çêèâôû",
}

# --- stopwords ------------------------------------------------------------

_STOPWORDS: dict[str, tuple[str, ...]] = {
    "en": ("the", "and", "you", "please", "hello", "hi", "resume", "cv",
           "send", "my", "is", "for", "job", "work", "thanks", "thank",
           "where", "how", "what", "can", "want", "apply", "vacancy"),
    "ru": ("привет", "здравствуйте", "резюме", "отправить", "отправил",
           "спасибо", "пожалуйста", "работа", "вакансия", "как", "что",
           "где", "можно", "хочу", "добрый", "день", "это", "мне", "не"),
    "uk": ("привіт", "резюме", "дякую", "будь", "ласка", "робота",
           "вакансія", "як", "що", "де", "можна", "хочу", "добрий"),
    "uz": ("salom", "rahmat", "iltimos", "yubordim", "yuboring", "ish",
           "ishga", "vakansiya", "rezyume", "hujjat", "qanday", "qayerda",
           "menga", "kerak", "bormi", "xayrli", "assalomu", "alaykum",
           "javob", "men", "uchun", "bilan", "yoq", "yo'q"),
    "kk": ("сәлем", "рақмет", "жұмыс", "түйіндеме", "қалай", "қайда",
           "маған", "керек", "мен", "үшін", "жіберу"),
    "ky": ("салам", "рахмат", "иш", "резюме", "кандай", "кайда", "мага",
           "керек", "мен", "үчүн", "жиберүү"),
    "tg": ("салом", "ташаккур", "кор", "резюме", "чӣ", "кучо", "ба",
           "ман", "лозим", "мехохам"),
    "tr": ("merhaba", "teşekkür", "lütfen", "iş", "özgeçmiş", "nasıl",
           "nerede", "için", "gönder", "gönderdim", "istiyorum", "var"),
    "az": ("salam", "təşəkkür", "zəhmət", "olmasa", "iş", "necə", "harada",
           "üçün", "göndər", "göndərdim", "istəyirəm"),
    "de": ("hallo", "danke", "bitte", "arbeit", "lebenslauf", "wie", "wo",
           "ich", "und", "nicht", "senden", "guten", "tag"),
    "fr": ("bonjour", "merci", "voici", "travail", "emploi", "comment",
           "où", "je", "mon", "envoyer", "envoyé", "pour", "cherche"),
    "es": ("hola", "gracias", "por", "favor", "trabajo", "curriculum",
           "como", "donde", "quiero", "enviar", "envié", "buenos", "días"),
    "hi": ("नमस्ते", "धन्यवाद", "कृपया", "काम", "नौकरी", "कैसे", "कहाँ",
           "मुझे", "भेज", "चाहिए"),
    "ar": ("مرحبا", "شكرا", "السلام", "عمل", "وظيفة", "كيف", "أين",
           "أريد", "إرسال", "من", "فضلك"),
    "fa": ("سلام", "ممنون", "متشکرم", "کار", "شغل", "چطور", "کجا",
           "میخواهم", "ارسال", "لطفا"),
}

_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)

# Uzbek Latin suffixes/bigrams that rarely show up in English or Turkish.
_UZ_HINTS = re.compile(
    r"\b(men|siz|bor|yo[q'ʻ]|ishla|hujjat|yubor|kerak|qil|bo[l'ʻ]|uchun)",
    re.IGNORECASE,
)


def _normalize(text: str) -> str:
    # Keep combining marks out of the way but preserve ʻ / ʼ (Uzbek).
    return unicodedata.normalize("NFC", text).casefold()


def _score_stopwords(words: list[str], candidates: tuple[str, ...]) -> dict[str, int]:
    scores: dict[str, int] = {}
    wordset = set(words)
    for lang in candidates:
        hits = sum(1 for w in _STOPWORDS.get(lang, ()) if w in wordset)
        if hits:
            scores[lang] = hits
    return scores


def detect(text: str | None) -> str | None:
    """Best-effort language code, or None if undecided."""
    if not text:
        return None
    norm = _normalize(text)
    letters = [c for c in norm if c.isalpha()]
    if len(letters) < 2:
        return None

    words = _WORD_RE.findall(norm)
    script = _dominant_script(norm)

    if script == "hangul":
        return "ko"
    if script in {"han", "kana"}:
        return "zh" if script == "han" else None
    if script == "devanagari":
        return "hi"

    if script == "arabic":
        # Persian uses letters Arabic does not: پ چ ژ گ
        if any(c in norm for c in "پچژگ"):
            return "fa"
        scores = _score_stopwords(words, ("fa", "ar"))
        if scores:
            return max(scores, key=lambda k: scores[k])
        return "ar"

    if script == "cyrillic":
        marker_scores: dict[str, int] = {}
        for lang, markers in _CYRILLIC_MARKERS.items():
            hits = sum(norm.count(m) for m in markers)
            if hits:
                marker_scores[lang] = hits
        stop_scores = _score_stopwords(words, ("ru", "uk", "kk", "ky", "tg"))
        # Stopword hits weigh more than a single stray letter.
        total: dict[str, int] = {}
        for lang in set(marker_scores) | set(stop_scores):
            total[lang] = marker_scores.get(lang, 0) + 3 * stop_scores.get(lang, 0)
        if total:
            best = max(total, key=lambda k: total[k])
            if total[best] >= 2:
                return best
        return "ru"  # default Cyrillic

    if script == "latin":
        marker_scores: dict[str, int] = {}
        for lang, markers in _LATIN_MARKERS.items():
            hits = sum(norm.count(m) for m in markers)
            if hits:
                marker_scores[lang] = hits
        stop_scores = _score_stopwords(
            words, ("en", "uz", "tr", "az", "de", "fr", "es")
        )
        if _UZ_HINTS.search(norm):
            stop_scores["uz"] = stop_scores.get("uz", 0) + 1

        total: dict[str, int] = {}
        for lang in set(marker_scores) | set(stop_scores):
            total[lang] = marker_scores.get(lang, 0) + 3 * stop_scores.get(lang, 0)
        if total:
            best = max(total, key=lambda k: total[k])
            if total[best] >= 2:
                return best
        return None  # unknown Latin text -> let caller use Telegram locale

    return None


def normalize_locale(code: str | None) -> str | None:
    """Map a Telegram language_code ('uz-UZ', 'pt-br') onto a supported code."""
    if not code:
        return None
    base = code.replace("_", "-").split("-")[0].lower()
    aliases = {
        "pt": "es",   # closest Romance translation we ship
        "it": "es",
        "ca": "es",
        "nl": "de",
        "be": "ru",
        "mo": "ru",
        "ja": "en",
        "tk": "tr",
        "ug": "ar",
        "ps": "fa",
        "ur": "fa",
        "bn": "hi",
        "ne": "hi",
    }
    base = aliases.get(base, base)
    return base if base in SUPPORTED else None


def pick_language(
    text: str | None,
    telegram_locale: str | None,
    stored: str | None = None,
    default: str = "en",
) -> str:
    """Resolve the language to answer in, best signal first."""
    return (
        detect(text)
        or normalize_locale(telegram_locale)
        or (stored if stored in SUPPORTED else None)
        or (default if default in SUPPORTED else "en")
    )
