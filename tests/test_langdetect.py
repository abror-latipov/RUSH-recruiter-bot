import pytest

from rush_bot.i18n import MESSAGES
from rush_bot.langdetect import SUPPORTED, detect, normalize_locale, pick_language


@pytest.mark.parametrize(
    "text,expected",
    [
        # Uzbek (Latin)
        ("Salom, men ishga kirmoqchiman. Rahmat!", "uz"),
        ("Assalomu alaykum, rezyume yubordim", "uz"),
        ("Iltimos, qanday hujjat kerak?", "uz"),
        # Russian
        ("Здравствуйте, отправил резюме, спасибо", "ru"),
        ("Привет! Как отправить резюме?", "ru"),
        # Ukrainian
        ("Привіт, дякую, надіслав резюме", "uk"),
        # Kazakh
        ("Сәлем, түйіндемемді жібердім, рақмет", "kk"),
        # Kyrgyz
        ("Салам, резюме жибердим, рахмат, мага иш керек", "ky"),
        # Tajik
        ("Салом, ташаккур, ман резюме фиристодам", "tg"),
        # Turkish
        ("Merhaba, özgeçmişimi gönderdim, teşekkürler", "tr"),
        # Azerbaijani
        ("Salam, təşəkkür edirəm, iş istəyirəm", "az"),
        # English
        ("Hello, I want to apply for the job, thanks", "en"),
        ("Hi, please tell me how to send my resume", "en"),
        # Other scripts
        ("مرحبا، أريد إرسال سيرتي الذاتية، شكرا", "ar"),
        ("سلام، میخواهم رزومه ارسال کنم", "fa"),
        ("您好，我想申请这个职位", "zh"),
        ("안녕하세요, 지원하고 싶습니다", "ko"),
        ("नमस्ते, मुझे नौकरी चाहिए, धन्यवाद", "hi"),
        ("Hola, quiero enviar mi curriculum, gracias", "es"),
        ("Bonjour, je voudrais envoyer mon CV, merci", "fr"),
        ("Hallo, ich möchte meinen Lebenslauf senden, danke", "de"),
    ],
)
def test_detects_language(text, expected):
    assert detect(text) == expected


@pytest.mark.parametrize("text", [None, "", "a", "...", "123456", "😀😀"])
def test_undecided_returns_none(text):
    assert detect(text) is None


def test_unknown_latin_defers_to_locale():
    # No recognisable stopwords: the detector must abstain so the caller can
    # fall back to the user's Telegram language.
    assert detect("xyzzy plugh frobnitz") is None


def test_cyrillic_without_markers_defaults_to_russian():
    assert detect("Документ прикреплен") == "ru"


@pytest.mark.parametrize(
    "code,expected",
    [
        ("ru", "ru"),
        ("ru-RU", "ru"),
        ("uz-UZ", "uz"),
        ("en_GB", "en"),
        ("pt-BR", "es"),   # closest translation we ship
        ("it", "es"),
        ("nl", "de"),
        ("xx", None),
        (None, None),
    ],
)
def test_normalize_locale(code, expected):
    assert normalize_locale(code) == expected


def test_pick_language_prefers_message_text():
    assert pick_language("Salom, rahmat", "ru-RU", "en", "en") == "uz"


def test_pick_language_falls_back_to_locale():
    # A photo with no caption: nothing to detect, so use the client language.
    assert pick_language(None, "ru-RU", None, "en") == "ru"


def test_pick_language_falls_back_to_stored_then_default():
    assert pick_language(None, None, "uz", "en") == "uz"
    assert pick_language(None, None, None, "ru") == "ru"
    assert pick_language(None, "xx", "zz", "qq") == "en"


def test_every_supported_language_has_messages():
    assert set(SUPPORTED) == set(MESSAGES), "SUPPORTED and MESSAGES disagree"


def test_no_translation_is_missing_a_key():
    expected = set(MESSAGES["en"])
    for lang, bundle in MESSAGES.items():
        assert set(bundle) == expected, f"{lang} keys differ: {expected ^ set(bundle)}"


def test_all_placeholders_resolve():
    from rush_bot.i18n import t

    for lang in MESSAGES:
        for key in MESSAGES[lang]:
            out = t(lang, key, formats="PDF / DOCX", filename="cv.jpg",
                    phone="+998901234567", max_mb=20)
            assert "{" not in out, f"unresolved placeholder in {lang}/{key}: {out}"
            assert out.strip(), f"{lang}/{key} is empty"
