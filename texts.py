"""Everything the bot says. Candidates: Uzbek or Russian. Recruiters: Russian."""

CHOOSE_LANGUAGE = "Tilni tanlang 👇\nВыберите язык 👇"

LANGUAGES = {
    "uz": "🇺🇿 Oʻzbekcha",
    "ru": "🇷🇺 Русский",
}

TEXTS = {
    "uz": {
        "language_set": (
            "Assalomu alaykum! 👋\n"
            "Bu bot orqali rezyumeingizni rekruterimizga yuborishingiz mumkin."
        ),
        "ask_phone": (
            "Avval telefon raqamingizni yuboring: pastdagi «📱 Raqamni yuborish» "
            "tugmasini bosing yoki raqamni yozing (masalan, +998 90 123 45 67)."
        ),
        "phone_button": "📱 Raqamni yuborish",
        "cv_waiting_for_phone": (
            "Faylingizni oldik 👍 Uni yuborishimiz uchun telefon raqamingiz kerak: "
            "«📱 Raqamni yuborish» tugmasini bosing yoki raqamni yozing."
        ),
        "not_your_contact": (
            "Bu boshqa odamning kontakti. Iltimos, oʻz raqamingizni yuboring: "
            "«📱 Raqamni yuborish» tugmasini bosing."
        ),
        "phone_saved": "Rahmat! Raqamingiz saqlandi ✅",
        "ask_cv": "Endi rezyumeingizni PDF yoki DOCX fayl qilib yuboring: 📎 → Fayl.",
        "wrong_format": (
            "❌ Bu fayl turini qabul qila olmaymiz. Faqat PDF yoki DOCX fayl yuboring."
        ),
        "wrong_media": (
            "❌ Rasm, video yoki ovozli xabar qabul qilinmaydi. Rezyumeni PDF yoki "
            "DOCX fayl qilib yuboring: 📎 → Fayl (Galereya emas)."
        ),
        "sent": (
            "✅ Rezyumeingiz rekruterga yuborildi. Omad tilaymiz! "
            "Mos kelsangiz, siz bilan bogʻlanamiz."
        ),
        "send_failed": (
            "😔 Kechirasiz, hozir yuborib boʻlmadi. "
            "Birozdan soʻng faylni qayta yuboring."
        ),
    },
    "ru": {
        "language_set": (
            "Здравствуйте! 👋\n"
            "Через этого бота вы можете отправить резюме нашему рекрутеру."
        ),
        "ask_phone": (
            "Сначала отправьте номер телефона: нажмите кнопку «📱 Отправить номер» "
            "внизу или напишите номер (например, +998 90 123 45 67)."
        ),
        "phone_button": "📱 Отправить номер",
        "cv_waiting_for_phone": (
            "Файл получили 👍 Чтобы отправить его, нужен ваш номер телефона: "
            "нажмите «📱 Отправить номер» или напишите номер."
        ),
        "not_your_contact": (
            "Это чужой контакт. Пожалуйста, отправьте свой номер: "
            "нажмите «📱 Отправить номер»."
        ),
        "phone_saved": "Спасибо! Номер сохранён ✅",
        "ask_cv": "Теперь отправьте резюме файлом PDF или DOCX: 📎 → Файл.",
        "wrong_format": "❌ Этот тип файла не подходит. Отправьте файл PDF или DOCX.",
        "wrong_media": (
            "❌ Фото, видео и голосовые не принимаются. Отправьте резюме файлом "
            "PDF или DOCX: 📎 → Файл (не Галерея)."
        ),
        "sent": (
            "✅ Ваше резюме отправлено рекрутеру. Удачи! "
            "Если вы нам подойдёте, мы с вами свяжемся."
        ),
        "send_failed": (
            "😔 Извините, сейчас не получилось отправить. "
            "Попробуйте отправить файл ещё раз чуть позже."
        ),
    },
}

# Shown before a language is chosen (for example right after a restart).
PHONE_BUTTON_BOTH = "📱 Raqamni yuborish / Отправить номер"

# --- recruiters (Russian) ----------------------------------------------------

CARD_TITLE = "📄 <b>Новое резюме</b>"
CARD_LANGUAGE = {"uz": "узбекский", "ru": "русский"}

CHAT_CONNECTED = "✅ Этот чат получает резюме.\nID чата: <code>{chat_id}</code>"
CHAT_NOT_CONNECTED = (
    "ID этого чата: <code>{chat_id}</code>\n\n"
    "Чтобы резюме приходили сюда: Railway → сервис бота → Variables → "
    "<code>RECRUITER_CHAT_ID</code> = этот ID, затем Redeploy."
)
