"""Candidate-facing messages.

Every string takes {formats} (e.g. "PDF / DOCX"), and some also take
{filename}, {phone} or {max_mb}. English is the fallback for any key missing
from a translation.
"""

from __future__ import annotations

MESSAGES: dict[str, dict[str, str]] = {
    # ---------------------------------------------------------------- English
    "en": {
        "greeting": (
            "👋 Hello! I collect applications for our recruiting team.\n\n"
            "Two quick steps:\n"
            "1️⃣ Share your phone number\n"
            "2️⃣ Send your CV as a {formats} file\n\n"
            "A recruiter will review it and get in touch with you."
        ),
        "ask_phone": (
            "📱 Please send your phone number — tap the button below, "
            "or just type it (example: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Got it: {phone}\n\nNow please send your CV as a {formats} file."
        ),
        "need_phone_first": (
            "📱 Before I can pass your CV on, I need your phone number. "
            "Please send it first — tap the button below or type it."
        ),
        "invalid_phone": (
            "🤔 That doesn't look like a phone number. Please try again, "
            "for example: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Thank you, but I can only accept a CV as a {formats} file.\n\n"
            "You sent “{filename}”. Please save or export your CV as {formats} "
            "and send it again."
        ),
        "photo_not_accepted": (
            "🙏 Thank you, but I can't accept a photo or screenshot of a CV.\n\n"
            "Please send it as a {formats} file. On your phone: tap 📎 and "
            "choose “File” instead of “Gallery”."
        ),
        "text_not_accepted": (
            "🙏 Thank you! Please send your CV as an attached {formats} file "
            "rather than as message text. Tap 📎 and choose “File”."
        ),
        "media_not_accepted": (
            "🙏 Thank you, but I can only accept a CV as a {formats} file. "
            "Please attach the document with the 📎 button."
        ),
        "received": (
            "✅ Thank you! Your CV has been sent to our recruiter.\n\n"
            "If you're a match, they will contact you on {phone}. Good luck!"
        ),
        "help": (
            "I collect CVs for our recruiting team.\n\n"
            "/start — begin\n"
            "/phone — change your phone number\n\n"
            "Send your CV as a {formats} file."
        ),
        "too_big": (
            "🙏 That file is larger than {max_mb} MB. "
            "Please send a smaller {formats} file."
        ),
        "error": (
            "⚠️ Something went wrong on our side. "
            "Please try sending the file again in a minute."
        ),
        "btn_phone": "📱 Share my phone number",
    },
    # ---------------------------------------------------------------- Russian
    "ru": {
        "greeting": (
            "👋 Здравствуйте! Я принимаю заявки для нашей команды по подбору "
            "персонала.\n\n"
            "Два простых шага:\n"
            "1️⃣ Отправьте свой номер телефона\n"
            "2️⃣ Отправьте резюме файлом {formats}\n\n"
            "Рекрутер рассмотрит его и свяжется с вами."
        ),
        "ask_phone": (
            "📱 Пожалуйста, отправьте свой номер телефона — нажмите кнопку "
            "ниже или напишите его (например: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Записал: {phone}\n\n"
            "Теперь, пожалуйста, отправьте резюме файлом {formats}."
        ),
        "need_phone_first": (
            "📱 Чтобы передать резюме рекрутеру, мне нужен ваш номер телефона. "
            "Пожалуйста, сначала отправьте его — нажмите кнопку ниже или "
            "напишите номер."
        ),
        "invalid_phone": (
            "🤔 Это не похоже на номер телефона. Попробуйте ещё раз, "
            "например: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Спасибо, но я могу принять резюме только файлом {formats}.\n\n"
            "Вы отправили «{filename}». Пожалуйста, сохраните резюме в "
            "формате {formats} и отправьте снова."
        ),
        "photo_not_accepted": (
            "🙏 Спасибо, но я не могу принять фото или скриншот резюме.\n\n"
            "Отправьте его, пожалуйста, файлом {formats}. На телефоне: "
            "нажмите 📎 и выберите «Файл», а не «Галерея»."
        ),
        "text_not_accepted": (
            "🙏 Спасибо! Пожалуйста, отправьте резюме прикреплённым файлом "
            "{formats}, а не текстом сообщения. Нажмите 📎 и выберите «Файл»."
        ),
        "media_not_accepted": (
            "🙏 Спасибо, но резюме я принимаю только файлом {formats}. "
            "Прикрепите документ через кнопку 📎."
        ),
        "received": (
            "✅ Спасибо! Ваше резюме отправлено нашему рекрутеру.\n\n"
            "Если вы подходите, с вами свяжутся по номеру {phone}. Удачи!"
        ),
        "help": (
            "Я собираю резюме для нашей команды по подбору персонала.\n\n"
            "/start — начать\n"
            "/phone — изменить номер телефона\n\n"
            "Отправьте резюме файлом {formats}."
        ),
        "too_big": (
            "🙏 Этот файл больше {max_mb} МБ. "
            "Пожалуйста, отправьте файл {formats} меньшего размера."
        ),
        "error": (
            "⚠️ У нас произошла ошибка. Пожалуйста, попробуйте отправить файл "
            "ещё раз через минуту."
        ),
        "btn_phone": "📱 Отправить мой номер",
    },
    # ----------------------------------------------------------------- Uzbek
    "uz": {
        "greeting": (
            "👋 Assalomu alaykum! Men ishga qabul qilish boʻlimimiz uchun "
            "arizalarni qabul qilaman.\n\n"
            "Ikki oddiy qadam:\n"
            "1️⃣ Telefon raqamingizni yuboring\n"
            "2️⃣ Rezyumeni {formats} fayl koʻrinishida yuboring\n\n"
            "Rekruter uni koʻrib chiqadi va siz bilan bogʻlanadi."
        ),
        "ask_phone": (
            "📱 Iltimos, telefon raqamingizni yuboring — pastdagi tugmani "
            "bosing yoki raqamni yozing (masalan: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Qabul qilindi: {phone}\n\n"
            "Endi, iltimos, rezyumeni {formats} fayl koʻrinishida yuboring."
        ),
        "need_phone_first": (
            "📱 Rezyumeingizni rekruterga yuborishim uchun telefon raqamingiz "
            "kerak. Iltimos, avval raqamingizni yuboring — pastdagi tugmani "
            "bosing yoki yozing."
        ),
        "invalid_phone": (
            "🤔 Bu telefon raqamiga oʻxshamaydi. Iltimos, qayta kiriting, "
            "masalan: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Rahmat, lekin men rezyumeni faqat {formats} fayl koʻrinishida "
            "qabul qila olaman.\n\n"
            "Siz «{filename}» faylini yubordingiz. Iltimos, rezyumeni "
            "{formats} formatida saqlab, qaytadan yuboring."
        ),
        "photo_not_accepted": (
            "🙏 Rahmat, lekin rezyumening rasmi yoki skrinshotini qabul qila "
            "olmayman.\n\n"
            "Iltimos, uni {formats} fayl koʻrinishida yuboring. Telefonda: "
            "📎 tugmasini bosib, «Galereya» emas, «Fayl»ni tanlang."
        ),
        "text_not_accepted": (
            "🙏 Rahmat! Iltimos, rezyumeni xabar matni sifatida emas, "
            "{formats} fayl koʻrinishida ilova qilib yuboring. "
            "📎 tugmasini bosib «Fayl»ni tanlang."
        ),
        "media_not_accepted": (
            "🙏 Rahmat, lekin rezyumeni faqat {formats} fayl koʻrinishida "
            "qabul qilaman. Iltimos, hujjatni 📎 tugmasi orqali ilova qiling."
        ),
        "received": (
            "✅ Rahmat! Rezyumeingiz rekruterimizga yuborildi.\n\n"
            "Agar mos kelsangiz, siz bilan {phone} raqami orqali bogʻlanadilar. "
            "Omad!"
        ),
        "help": (
            "Men ishga qabul boʻlimi uchun rezyumelarni yigʻaman.\n\n"
            "/start — boshlash\n"
            "/phone — telefon raqamini oʻzgartirish\n\n"
            "Rezyumeni {formats} fayl koʻrinishida yuboring."
        ),
        "too_big": (
            "🙏 Bu fayl {max_mb} MB dan katta. "
            "Iltimos, kichikroq {formats} fayl yuboring."
        ),
        "error": (
            "⚠️ Bizning tomonda xatolik yuz berdi. Iltimos, bir daqiqadan "
            "soʻng faylni qayta yuborib koʻring."
        ),
        "btn_phone": "📱 Raqamimni yuborish",
    },
    # ----------------------------------------------------------------- Kazakh
    "kk": {
        "greeting": (
            "👋 Сәлеметсіз бе! Мен жұмысқа қабылдау тобымыз үшін өтінімдерді "
            "жинаймын.\n\n"
            "Екі қарапайым қадам:\n"
            "1️⃣ Телефон нөміріңізді жіберіңіз\n"
            "2️⃣ Түйіндемеңізді {formats} файл түрінде жіберіңіз\n\n"
            "Рекрутер оны қарап, сізбен байланысады."
        ),
        "ask_phone": (
            "📱 Телефон нөміріңізді жіберіңіз — төмендегі түймені басыңыз "
            "немесе нөмірді жазыңыз (мысалы: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Қабылданды: {phone}\n\n"
            "Енді түйіндемеңізді {formats} файл түрінде жіберіңіз."
        ),
        "need_phone_first": (
            "📱 Түйіндемеңізді рекрутерге жіберу үшін телефон нөміріңіз қажет. "
            "Алдымен нөміріңізді жіберіңіз."
        ),
        "invalid_phone": (
            "🤔 Бұл телефон нөміріне ұқсамайды. Қайталап көріңіз, "
            "мысалы: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Рақмет, бірақ мен түйіндемені тек {formats} файл түрінде "
            "қабылдай аламын.\n\n"
            "Сіз «{filename}» файлын жібердіңіз. Түйіндемеңізді {formats} "
            "форматында сақтап, қайта жіберіңіз."
        ),
        "photo_not_accepted": (
            "🙏 Рақмет, бірақ түйіндеменің фотосын немесе скриншотын "
            "қабылдай алмаймын.\n\n"
            "Оны {formats} файл түрінде жіберіңіз. Телефонда: 📎 түймесін "
            "басып, «Галерея» емес, «Файл» таңдаңыз."
        ),
        "text_not_accepted": (
            "🙏 Рақмет! Түйіндемеңізді хабар мәтіні ретінде емес, {formats} "
            "файл түрінде тіркеп жіберіңіз. 📎 түймесін басып «Файл» таңдаңыз."
        ),
        "media_not_accepted": (
            "🙏 Рақмет, бірақ түйіндемені тек {formats} файл түрінде "
            "қабылдаймын. Құжатты 📎 түймесі арқылы тіркеңіз."
        ),
        "received": (
            "✅ Рақмет! Түйіндемеңіз рекрутерімізге жіберілді.\n\n"
            "Егер сәйкес келсеңіз, сізбен {phone} нөмірі арқылы байланысады. "
            "Сәттілік!"
        ),
        "help": (
            "Мен жұмысқа қабылдау тобы үшін түйіндемелерді жинаймын.\n\n"
            "/start — бастау\n"
            "/phone — телефон нөмірін өзгерту\n\n"
            "Түйіндемеңізді {formats} файл түрінде жіберіңіз."
        ),
        "too_big": (
            "🙏 Бұл файл {max_mb} МБ-тан үлкен. "
            "Кішірек {formats} файл жіберіңіз."
        ),
        "error": (
            "⚠️ Бізде қате кетті. Бір минуттан кейін файлды қайта жіберіп "
            "көріңіз."
        ),
        "btn_phone": "📱 Нөмірімді жіберу",
    },
    # ----------------------------------------------------------------- Kyrgyz
    "ky": {
        "greeting": (
            "👋 Салам! Мен ишке кабыл алуу топтобуз үчүн арыздарды кабыл "
            "алам.\n\n"
            "Эки жөнөкөй кадам:\n"
            "1️⃣ Телефон номериңизди жибериңиз\n"
            "2️⃣ Резюмеңизди {formats} файл түрүндө жибериңиз\n\n"
            "Рекрутер аны карап, сиз менен байланышат."
        ),
        "ask_phone": (
            "📱 Телефон номериңизди жибериңиз — ылдыйдагы баскычты басыңыз "
            "же номерди жазыңыз (мисалы: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Кабыл алынды: {phone}\n\n"
            "Эми резюмеңизди {formats} файл түрүндө жибериңиз."
        ),
        "need_phone_first": (
            "📱 Резюмеңизди рекрутерге жиберүү үчүн телефон номериңиз керек. "
            "Адегенде номериңизди жибериңиз."
        ),
        "invalid_phone": (
            "🤔 Бул телефон номерине окшобойт. Кайра аракет кылыңыз, "
            "мисалы: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Рахмат, бирок мен резюмени {formats} файл түрүндө гана кабыл "
            "ала алам.\n\n"
            "Сиз «{filename}» файлын жибердиңиз. Резюмеңизди {formats} "
            "форматында сактап, кайра жибериңиз."
        ),
        "photo_not_accepted": (
            "🙏 Рахмат, бирок резюменин сүрөтүн же скриншотун кабыл ала "
            "албайм.\n\n"
            "Аны {formats} файл түрүндө жибериңиз. Телефондо: 📎 баскычын "
            "басып, «Галерея» эмес, «Файл» тандаңыз."
        ),
        "text_not_accepted": (
            "🙏 Рахмат! Резюмеңизди билдирүүнүн тексти катары эмес, {formats} "
            "файл түрүндө тиркеп жибериңиз. 📎 баскычын басып «Файл» тандаңыз."
        ),
        "media_not_accepted": (
            "🙏 Рахмат, бирок резюмени {formats} файл түрүндө гана кабыл алам. "
            "Документти 📎 баскычы аркылуу тиркеңиз."
        ),
        "received": (
            "✅ Рахмат! Резюмеңиз рекрутерибизге жиберилди.\n\n"
            "Эгер шайкеш келсеңиз, сиз менен {phone} номери аркылуу "
            "байланышат. Ийгилик!"
        ),
        "help": (
            "Мен ишке кабыл алуу тобу үчүн резюмелерди жыйнайм.\n\n"
            "/start — баштоо\n"
            "/phone — телефон номерин өзгөртүү\n\n"
            "Резюмеңизди {formats} файл түрүндө жибериңиз."
        ),
        "too_big": (
            "🙏 Бул файл {max_mb} МБ дан чоң. "
            "Кичирээк {formats} файл жибериңиз."
        ),
        "error": (
            "⚠️ Бизде ката кетти. Бир мүнөттөн кийин файлды кайра жиберип "
            "көрүңүз."
        ),
        "btn_phone": "📱 Номеримди жиберүү",
    },
    # ----------------------------------------------------------------- Tajik
    "tg": {
        "greeting": (
            "👋 Салом! Ман барои гурӯҳи кадрҳои мо дархостҳоро қабул "
            "мекунам.\n\n"
            "Ду қадами содда:\n"
            "1️⃣ Рақами телефонатонро фиристед\n"
            "2️⃣ Резюмеи худро ҳамчун файли {formats} фиристед\n\n"
            "Рекрутер онро дида, бо шумо тамос мегирад."
        ),
        "ask_phone": (
            "📱 Лутфан рақами телефонатонро фиристед — тугмаи поёнро пахш "
            "кунед ё рақамро нависед (мисол: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Қабул шуд: {phone}\n\n"
            "Акнун лутфан резюмеи худро ҳамчун файли {formats} фиристед."
        ),
        "need_phone_first": (
            "📱 Барои ба рекрутер фиристодани резюмеатон рақами телефонатон "
            "лозим аст. Лутфан аввал рақамро фиристед."
        ),
        "invalid_phone": (
            "🤔 Ин ба рақами телефон монанд нест. Лутфан аз нав кӯшиш кунед, "
            "мисол: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Ташаккур, вале ман резюмеро танҳо ҳамчун файли {formats} "
            "қабул карда метавонам.\n\n"
            "Шумо «{filename}»-ро фиристодед. Лутфан резюмеро дар формати "
            "{formats} нигоҳ дошта, аз нав фиристед."
        ),
        "photo_not_accepted": (
            "🙏 Ташаккур, вале ман акс ё скриншоти резюмеро қабул карда "
            "наметавонам.\n\n"
            "Лутфан онро ҳамчун файли {formats} фиристед. Дар телефон: тугмаи "
            "📎-ро пахш карда, ба ҷои «Галерея» «Файл»-ро интихоб кунед."
        ),
        "text_not_accepted": (
            "🙏 Ташаккур! Лутфан резюмеро ҳамчун файли замимашудаи {formats} "
            "фиристед, на ҳамчун матни паём. Тугмаи 📎-ро пахш карда «Файл»-ро "
            "интихоб кунед."
        ),
        "media_not_accepted": (
            "🙏 Ташаккур, вале ман резюмеро танҳо ҳамчун файли {formats} қабул "
            "мекунам. Лутфан ҳуҷҷатро бо тугмаи 📎 замима кунед."
        ),
        "received": (
            "✅ Ташаккур! Резюмеи шумо ба рекрутери мо фиристода шуд.\n\n"
            "Агар мувофиқ бошед, бо шумо тавассути {phone} тамос мегиранд. "
            "Барори кор!"
        ),
        "help": (
            "Ман барои гурӯҳи кадрҳои мо резюмеҳоро ҷамъ мекунам.\n\n"
            "/start — оғоз\n"
            "/phone — тағйири рақами телефон\n\n"
            "Резюмеро ҳамчун файли {formats} фиристед."
        ),
        "too_big": (
            "🙏 Ин файл аз {max_mb} МБ калонтар аст. "
            "Лутфан файли хурдтари {formats} фиристед."
        ),
        "error": (
            "⚠️ Дар тарафи мо хато рух дод. Лутфан баъди як дақиқа файлро аз "
            "нав фиристед."
        ),
        "btn_phone": "📱 Фиристодани рақами ман",
    },
    # ---------------------------------------------------------------- Turkish
    "tr": {
        "greeting": (
            "👋 Merhaba! İşe alım ekibimiz için başvuruları topluyorum.\n\n"
            "İki basit adım:\n"
            "1️⃣ Telefon numaranızı gönderin\n"
            "2️⃣ Özgeçmişinizi {formats} dosyası olarak gönderin\n\n"
            "Bir işe alım uzmanı inceleyip size ulaşacak."
        ),
        "ask_phone": (
            "📱 Lütfen telefon numaranızı gönderin — aşağıdaki düğmeye "
            "dokunun veya numarayı yazın (örnek: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Alındı: {phone}\n\n"
            "Şimdi lütfen özgeçmişinizi {formats} dosyası olarak gönderin."
        ),
        "need_phone_first": (
            "📱 Özgeçmişinizi iletebilmem için telefon numaranız gerekiyor. "
            "Lütfen önce numaranızı gönderin."
        ),
        "invalid_phone": (
            "🤔 Bu bir telefon numarasına benzemiyor. Lütfen tekrar deneyin, "
            "örnek: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Teşekkürler, ancak özgeçmişi yalnızca {formats} dosyası olarak "
            "kabul edebiliyorum.\n\n"
            "«{filename}» dosyasını gönderdiniz. Lütfen özgeçmişinizi "
            "{formats} olarak kaydedip tekrar gönderin."
        ),
        "photo_not_accepted": (
            "🙏 Teşekkürler, ancak özgeçmişin fotoğrafını veya ekran "
            "görüntüsünü kabul edemiyorum.\n\n"
            "Lütfen {formats} dosyası olarak gönderin. Telefonda: 📎 düğmesine "
            "dokunup «Galeri» yerine «Dosya» seçin."
        ),
        "text_not_accepted": (
            "🙏 Teşekkürler! Lütfen özgeçmişinizi mesaj metni olarak değil, "
            "ekli bir {formats} dosyası olarak gönderin. 📎 düğmesine dokunup "
            "«Dosya» seçin."
        ),
        "media_not_accepted": (
            "🙏 Teşekkürler, ancak özgeçmişi yalnızca {formats} dosyası olarak "
            "kabul ediyorum. Lütfen belgeyi 📎 düğmesiyle ekleyin."
        ),
        "received": (
            "✅ Teşekkürler! Özgeçmişiniz işe alım uzmanımıza iletildi.\n\n"
            "Uygun bulunursanız {phone} numarasından size ulaşacaklar. "
            "İyi şanslar!"
        ),
        "help": (
            "İşe alım ekibimiz için özgeçmiş topluyorum.\n\n"
            "/start — başla\n"
            "/phone — telefon numarasını değiştir\n\n"
            "Özgeçmişinizi {formats} dosyası olarak gönderin."
        ),
        "too_big": (
            "🙏 Bu dosya {max_mb} MB'tan büyük. "
            "Lütfen daha küçük bir {formats} dosyası gönderin."
        ),
        "error": (
            "⚠️ Tarafımızda bir hata oluştu. Lütfen bir dakika sonra dosyayı "
            "tekrar gönderin."
        ),
        "btn_phone": "📱 Numaramı paylaş",
    },
    # ------------------------------------------------------------ Azerbaijani
    "az": {
        "greeting": (
            "👋 Salam! Mən işə qəbul komandamız üçün müraciətləri "
            "toplayıram.\n\n"
            "İki sadə addım:\n"
            "1️⃣ Telefon nömrənizi göndərin\n"
            "2️⃣ CV-nizi {formats} faylı kimi göndərin\n\n"
            "Rekruter onu nəzərdən keçirib sizinlə əlaqə saxlayacaq."
        ),
        "ask_phone": (
            "📱 Zəhmət olmasa telefon nömrənizi göndərin — aşağıdaki düyməyə "
            "toxunun və ya nömrəni yazın (məsələn: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Qeyd olundu: {phone}\n\n"
            "İndi zəhmət olmasa CV-nizi {formats} faylı kimi göndərin."
        ),
        "need_phone_first": (
            "📱 CV-nizi rekrutera göndərmək üçün telefon nömrəniz lazımdır. "
            "Zəhmət olmasa əvvəlcə nömrənizi göndərin."
        ),
        "invalid_phone": (
            "🤔 Bu telefon nömrəsinə bənzəmir. Yenidən cəhd edin, "
            "məsələn: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Təşəkkür edirəm, lakin CV-ni yalnız {formats} faylı kimi qəbul "
            "edə bilərəm.\n\n"
            "Siz «{filename}» faylını göndərdiniz. Zəhmət olmasa CV-ni "
            "{formats} formatında yadda saxlayıb yenidən göndərin."
        ),
        "photo_not_accepted": (
            "🙏 Təşəkkür edirəm, lakin CV-nin şəklini və ya ekran görüntüsünü "
            "qəbul edə bilmirəm.\n\n"
            "Zəhmət olmasa onu {formats} faylı kimi göndərin. Telefonda: "
            "📎 düyməsinə toxunub «Qalereya» yerinə «Fayl» seçin."
        ),
        "text_not_accepted": (
            "🙏 Təşəkkür edirəm! Zəhmət olmasa CV-nizi mesaj mətni kimi deyil, "
            "əlavə edilmiş {formats} faylı kimi göndərin. 📎 düyməsinə toxunub "
            "«Fayl» seçin."
        ),
        "media_not_accepted": (
            "🙏 Təşəkkür edirəm, lakin CV-ni yalnız {formats} faylı kimi qəbul "
            "edirəm. Zəhmət olmasa sənədi 📎 düyməsi ilə əlavə edin."
        ),
        "received": (
            "✅ Təşəkkür edirik! CV-niz rekruterimizə göndərildi.\n\n"
            "Uyğun olsanız, {phone} nömrəsi ilə sizinlə əlaqə saxlayacaqlar. "
            "Uğurlar!"
        ),
        "help": (
            "İşə qəbul komandamız üçün CV-lər toplayıram.\n\n"
            "/start — başla\n"
            "/phone — telefon nömrəsini dəyiş\n\n"
            "CV-nizi {formats} faylı kimi göndərin."
        ),
        "too_big": (
            "🙏 Bu fayl {max_mb} MB-dan böyükdür. "
            "Zəhmət olmasa daha kiçik {formats} faylı göndərin."
        ),
        "error": (
            "⚠️ Bizim tərəfdə xəta baş verdi. Zəhmət olmasa bir dəqiqə sonra "
            "faylı yenidən göndərin."
        ),
        "btn_phone": "📱 Nömrəmi paylaş",
    },
    # -------------------------------------------------------------- Ukrainian
    "uk": {
        "greeting": (
            "👋 Вітаю! Я приймаю заявки для нашої команди з підбору "
            "персоналу.\n\n"
            "Два прості кроки:\n"
            "1️⃣ Надішліть свій номер телефону\n"
            "2️⃣ Надішліть резюме файлом {formats}\n\n"
            "Рекрутер розгляне його та звʼяжеться з вами."
        ),
        "ask_phone": (
            "📱 Будь ласка, надішліть свій номер телефону — натисніть кнопку "
            "нижче або напишіть його (наприклад: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Записав: {phone}\n\n"
            "Тепер, будь ласка, надішліть резюме файлом {formats}."
        ),
        "need_phone_first": (
            "📱 Щоб передати резюме рекрутеру, мені потрібен ваш номер "
            "телефону. Будь ласка, спершу надішліть його."
        ),
        "invalid_phone": (
            "🤔 Це не схоже на номер телефону. Спробуйте ще раз, "
            "наприклад: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Дякую, але я можу прийняти резюме лише файлом {formats}.\n\n"
            "Ви надіслали «{filename}». Будь ласка, збережіть резюме у "
            "форматі {formats} та надішліть знову."
        ),
        "photo_not_accepted": (
            "🙏 Дякую, але я не можу прийняти фото або скриншот резюме.\n\n"
            "Надішліть його, будь ласка, файлом {formats}. На телефоні: "
            "натисніть 📎 і виберіть «Файл», а не «Галерея»."
        ),
        "text_not_accepted": (
            "🙏 Дякую! Будь ласка, надішліть резюме прикріпленим файлом "
            "{formats}, а не текстом повідомлення. Натисніть 📎 і виберіть "
            "«Файл»."
        ),
        "media_not_accepted": (
            "🙏 Дякую, але резюме я приймаю лише файлом {formats}. "
            "Прикріпіть документ через кнопку 📎."
        ),
        "received": (
            "✅ Дякую! Ваше резюме надіслано нашому рекрутеру.\n\n"
            "Якщо ви підходите, з вами звʼяжуться за номером {phone}. "
            "Успіхів!"
        ),
        "help": (
            "Я збираю резюме для нашої команди з підбору персоналу.\n\n"
            "/start — почати\n"
            "/phone — змінити номер телефону\n\n"
            "Надішліть резюме файлом {formats}."
        ),
        "too_big": (
            "🙏 Цей файл більший за {max_mb} МБ. "
            "Будь ласка, надішліть менший файл {formats}."
        ),
        "error": (
            "⚠️ У нас сталася помилка. Будь ласка, спробуйте надіслати файл "
            "ще раз за хвилину."
        ),
        "btn_phone": "📱 Надіслати мій номер",
    },
    # ----------------------------------------------------------------- Arabic
    "ar": {
        "greeting": (
            "👋 مرحباً! أنا أستقبل طلبات التوظيف لفريق التوظيف لدينا.\n\n"
            "خطوتان بسيطتان:\n"
            "1️⃣ أرسل رقم هاتفك\n"
            "2️⃣ أرسل سيرتك الذاتية كملف {formats}\n\n"
            "سيراجعها أحد المسؤولين ويتواصل معك."
        ),
        "ask_phone": (
            "📱 يرجى إرسال رقم هاتفك — اضغط الزر أدناه أو اكتب الرقم "
            "(مثال: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ تم الحفظ: {phone}\n\n"
            "الآن يرجى إرسال سيرتك الذاتية كملف {formats}."
        ),
        "need_phone_first": (
            "📱 لكي أرسل سيرتك الذاتية إلى المسؤول، أحتاج رقم هاتفك. "
            "يرجى إرساله أولاً."
        ),
        "invalid_phone": (
            "🤔 هذا لا يبدو رقم هاتف. يرجى المحاولة مرة أخرى، "
            "مثال: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 شكراً لك، لكنني أستطيع قبول السيرة الذاتية كملف {formats} "
            "فقط.\n\n"
            "لقد أرسلت «{filename}». يرجى حفظ السيرة الذاتية بصيغة {formats} "
            "وإرسالها مرة أخرى."
        ),
        "photo_not_accepted": (
            "🙏 شكراً لك، لكنني لا أستطيع قبول صورة أو لقطة شاشة للسيرة "
            "الذاتية.\n\n"
            "يرجى إرسالها كملف {formats}. على الهاتف: اضغط 📎 واختر «ملف» "
            "بدلاً من «المعرض»."
        ),
        "text_not_accepted": (
            "🙏 شكراً لك! يرجى إرسال سيرتك الذاتية كملف {formats} مرفق، "
            "وليس كنص رسالة. اضغط 📎 واختر «ملف»."
        ),
        "media_not_accepted": (
            "🙏 شكراً لك، لكنني أقبل السيرة الذاتية كملف {formats} فقط. "
            "يرجى إرفاق المستند بالزر 📎."
        ),
        "received": (
            "✅ شكراً لك! تم إرسال سيرتك الذاتية إلى المسؤول عن التوظيف.\n\n"
            "إذا كنت مناسباً، سيتواصلون معك على {phone}. حظاً موفقاً!"
        ),
        "help": (
            "أجمع السير الذاتية لفريق التوظيف لدينا.\n\n"
            "/start — البدء\n"
            "/phone — تغيير رقم الهاتف\n\n"
            "أرسل سيرتك الذاتية كملف {formats}."
        ),
        "too_big": (
            "🙏 حجم هذا الملف أكبر من {max_mb} ميغابايت. "
            "يرجى إرسال ملف {formats} أصغر."
        ),
        "error": (
            "⚠️ حدث خطأ من جانبنا. يرجى إعادة إرسال الملف بعد دقيقة."
        ),
        "btn_phone": "📱 إرسال رقمي",
    },
    # ---------------------------------------------------------------- Persian
    "fa": {
        "greeting": (
            "👋 سلام! من درخواست‌های استخدام را برای تیم جذب ما دریافت "
            "می‌کنم.\n\n"
            "دو قدم ساده:\n"
            "1️⃣ شماره تلفن خود را بفرستید\n"
            "2️⃣ رزومه خود را به صورت فایل {formats} بفرستید\n\n"
            "کارشناس جذب آن را بررسی کرده و با شما تماس می‌گیرد."
        ),
        "ask_phone": (
            "📱 لطفاً شماره تلفن خود را بفرستید — دکمه زیر را بزنید یا شماره "
            "را بنویسید (مثال: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ ثبت شد: {phone}\n\n"
            "حالا لطفاً رزومه خود را به صورت فایل {formats} بفرستید."
        ),
        "need_phone_first": (
            "📱 برای ارسال رزومه شما به کارشناس جذب، به شماره تلفن شما نیاز "
            "دارم. لطفاً اول شماره را بفرستید."
        ),
        "invalid_phone": (
            "🤔 این شبیه شماره تلفن نیست. لطفاً دوباره تلاش کنید، "
            "مثال: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 سپاسگزارم، اما من رزومه را فقط به صورت فایل {formats} "
            "می‌پذیرم.\n\n"
            "شما «{filename}» را فرستادید. لطفاً رزومه را با فرمت {formats} "
            "ذخیره کرده و دوباره بفرستید."
        ),
        "photo_not_accepted": (
            "🙏 سپاسگزارم، اما نمی‌توانم عکس یا اسکرین‌شات رزومه را "
            "بپذیرم.\n\n"
            "لطفاً آن را به صورت فایل {formats} بفرستید. در تلفن: دکمه 📎 را "
            "بزنید و به جای «گالری» گزینه «فایل» را انتخاب کنید."
        ),
        "text_not_accepted": (
            "🙏 سپاسگزارم! لطفاً رزومه خود را به صورت فایل {formats} پیوست "
            "بفرستید، نه به صورت متن پیام. دکمه 📎 را بزنید و «فایل» را "
            "انتخاب کنید."
        ),
        "media_not_accepted": (
            "🙏 سپاسگزارم، اما رزومه را فقط به صورت فایل {formats} می‌پذیرم. "
            "لطفاً سند را با دکمه 📎 پیوست کنید."
        ),
        "received": (
            "✅ سپاسگزارم! رزومه شما به کارشناس جذب ما فرستاده شد.\n\n"
            "اگر مناسب باشید، با شماره {phone} با شما تماس می‌گیرند. "
            "موفق باشید!"
        ),
        "help": (
            "من رزومه‌ها را برای تیم جذب ما جمع‌آوری می‌کنم.\n\n"
            "/start — شروع\n"
            "/phone — تغییر شماره تلفن\n\n"
            "رزومه خود را به صورت فایل {formats} بفرستید."
        ),
        "too_big": (
            "🙏 این فایل بزرگ‌تر از {max_mb} مگابایت است. "
            "لطفاً فایل {formats} کوچک‌تری بفرستید."
        ),
        "error": (
            "⚠️ در سمت ما خطایی رخ داد. لطفاً یک دقیقه بعد فایل را دوباره "
            "بفرستید."
        ),
        "btn_phone": "📱 ارسال شماره من",
    },
    # ---------------------------------------------------------------- Spanish
    "es": {
        "greeting": (
            "👋 ¡Hola! Recibo las candidaturas para nuestro equipo de "
            "selección.\n\n"
            "Dos pasos sencillos:\n"
            "1️⃣ Envía tu número de teléfono\n"
            "2️⃣ Envía tu CV como archivo {formats}\n\n"
            "Un reclutador lo revisará y se pondrá en contacto contigo."
        ),
        "ask_phone": (
            "📱 Por favor, envía tu número de teléfono: pulsa el botón de "
            "abajo o escríbelo (ejemplo: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Anotado: {phone}\n\n"
            "Ahora envía tu CV como archivo {formats}, por favor."
        ),
        "need_phone_first": (
            "📱 Para enviar tu CV al reclutador necesito tu número de "
            "teléfono. Envíalo primero, por favor."
        ),
        "invalid_phone": (
            "🤔 Eso no parece un número de teléfono. Inténtalo de nuevo, "
            "por ejemplo: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Gracias, pero solo puedo aceptar el CV como archivo "
            "{formats}.\n\n"
            "Has enviado «{filename}». Guarda tu CV en {formats} y envíalo de "
            "nuevo, por favor."
        ),
        "photo_not_accepted": (
            "🙏 Gracias, pero no puedo aceptar fotos ni capturas de pantalla "
            "del CV.\n\n"
            "Envíalo como archivo {formats}, por favor. En el móvil: pulsa 📎 "
            "y elige «Archivo» en lugar de «Galería»."
        ),
        "text_not_accepted": (
            "🙏 ¡Gracias! Envía tu CV como archivo {formats} adjunto, no como "
            "texto del mensaje. Pulsa 📎 y elige «Archivo»."
        ),
        "media_not_accepted": (
            "🙏 Gracias, pero solo acepto el CV como archivo {formats}. "
            "Adjunta el documento con el botón 📎, por favor."
        ),
        "received": (
            "✅ ¡Gracias! Tu CV se ha enviado a nuestro reclutador.\n\n"
            "Si encajas en el puesto, te contactarán al {phone}. "
            "¡Mucha suerte!"
        ),
        "help": (
            "Recojo CV para nuestro equipo de selección.\n\n"
            "/start — empezar\n"
            "/phone — cambiar el número de teléfono\n\n"
            "Envía tu CV como archivo {formats}."
        ),
        "too_big": (
            "🙏 Ese archivo supera los {max_mb} MB. "
            "Envía un archivo {formats} más pequeño, por favor."
        ),
        "error": (
            "⚠️ Ha ocurrido un error por nuestra parte. Vuelve a enviar el "
            "archivo en un minuto, por favor."
        ),
        "btn_phone": "📱 Compartir mi número",
    },
    # ----------------------------------------------------------------- French
    "fr": {
        "greeting": (
            "👋 Bonjour ! Je reçois les candidatures pour notre équipe de "
            "recrutement.\n\n"
            "Deux étapes simples :\n"
            "1️⃣ Envoyez votre numéro de téléphone\n"
            "2️⃣ Envoyez votre CV en fichier {formats}\n\n"
            "Un recruteur l'examinera et vous contactera."
        ),
        "ask_phone": (
            "📱 Merci d'envoyer votre numéro de téléphone — appuyez sur le "
            "bouton ci-dessous ou écrivez-le (exemple : +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Noté : {phone}\n\n"
            "Envoyez maintenant votre CV en fichier {formats}, s'il vous plaît."
        ),
        "need_phone_first": (
            "📱 Pour transmettre votre CV au recruteur, j'ai besoin de votre "
            "numéro de téléphone. Merci de l'envoyer d'abord."
        ),
        "invalid_phone": (
            "🤔 Cela ne ressemble pas à un numéro de téléphone. Réessayez, "
            "par exemple : +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Merci, mais je ne peux accepter le CV qu'en fichier "
            "{formats}.\n\n"
            "Vous avez envoyé « {filename} ». Merci d'enregistrer votre CV en "
            "{formats} et de le renvoyer."
        ),
        "photo_not_accepted": (
            "🙏 Merci, mais je ne peux pas accepter de photo ni de capture "
            "d'écran du CV.\n\n"
            "Merci de l'envoyer en fichier {formats}. Sur téléphone : appuyez "
            "sur 📎 et choisissez « Fichier » plutôt que « Galerie »."
        ),
        "text_not_accepted": (
            "🙏 Merci ! Envoyez votre CV en fichier {formats} joint, et non "
            "dans le texte du message. Appuyez sur 📎 et choisissez « Fichier »."
        ),
        "media_not_accepted": (
            "🙏 Merci, mais je n'accepte le CV qu'en fichier {formats}. "
            "Merci de joindre le document avec le bouton 📎."
        ),
        "received": (
            "✅ Merci ! Votre CV a été transmis à notre recruteur.\n\n"
            "Si votre profil correspond, vous serez contacté au {phone}. "
            "Bonne chance !"
        ),
        "help": (
            "Je collecte les CV pour notre équipe de recrutement.\n\n"
            "/start — commencer\n"
            "/phone — changer de numéro de téléphone\n\n"
            "Envoyez votre CV en fichier {formats}."
        ),
        "too_big": (
            "🙏 Ce fichier dépasse {max_mb} Mo. "
            "Merci d'envoyer un fichier {formats} plus léger."
        ),
        "error": (
            "⚠️ Une erreur est survenue de notre côté. Merci de renvoyer le "
            "fichier dans une minute."
        ),
        "btn_phone": "📱 Partager mon numéro",
    },
    # ----------------------------------------------------------------- German
    "de": {
        "greeting": (
            "👋 Hallo! Ich nehme Bewerbungen für unser Recruiting-Team an.\n\n"
            "Zwei einfache Schritte:\n"
            "1️⃣ Senden Sie Ihre Telefonnummer\n"
            "2️⃣ Senden Sie Ihren Lebenslauf als {formats}-Datei\n\n"
            "Ein Recruiter prüft ihn und meldet sich bei Ihnen."
        ),
        "ask_phone": (
            "📱 Bitte senden Sie Ihre Telefonnummer — tippen Sie auf die "
            "Schaltfläche unten oder schreiben Sie die Nummer "
            "(Beispiel: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ Notiert: {phone}\n\n"
            "Bitte senden Sie nun Ihren Lebenslauf als {formats}-Datei."
        ),
        "need_phone_first": (
            "📱 Um Ihren Lebenslauf weiterzuleiten, brauche ich Ihre "
            "Telefonnummer. Bitte senden Sie sie zuerst."
        ),
        "invalid_phone": (
            "🤔 Das sieht nicht wie eine Telefonnummer aus. Bitte versuchen "
            "Sie es erneut, zum Beispiel: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 Vielen Dank, aber ich kann den Lebenslauf nur als "
            "{formats}-Datei annehmen.\n\n"
            "Sie haben „{filename}“ gesendet. Bitte speichern Sie ihn als "
            "{formats} und senden Sie ihn erneut."
        ),
        "photo_not_accepted": (
            "🙏 Vielen Dank, aber ich kann keine Fotos oder Screenshots des "
            "Lebenslaufs annehmen.\n\n"
            "Bitte senden Sie ihn als {formats}-Datei. Am Telefon: 📎 antippen "
            "und „Datei“ statt „Galerie“ wählen."
        ),
        "text_not_accepted": (
            "🙏 Vielen Dank! Bitte senden Sie Ihren Lebenslauf als angehängte "
            "{formats}-Datei, nicht als Nachrichtentext. Tippen Sie auf 📎 und "
            "wählen Sie „Datei“."
        ),
        "media_not_accepted": (
            "🙏 Vielen Dank, aber ich nehme den Lebenslauf nur als "
            "{formats}-Datei an. Bitte hängen Sie das Dokument über 📎 an."
        ),
        "received": (
            "✅ Vielen Dank! Ihr Lebenslauf wurde an unseren Recruiter "
            "weitergeleitet.\n\n"
            "Bei passendem Profil meldet er sich unter {phone}. Viel Erfolg!"
        ),
        "help": (
            "Ich sammle Lebensläufe für unser Recruiting-Team.\n\n"
            "/start — starten\n"
            "/phone — Telefonnummer ändern\n\n"
            "Senden Sie Ihren Lebenslauf als {formats}-Datei."
        ),
        "too_big": (
            "🙏 Diese Datei ist größer als {max_mb} MB. "
            "Bitte senden Sie eine kleinere {formats}-Datei."
        ),
        "error": (
            "⚠️ Bei uns ist ein Fehler aufgetreten. Bitte senden Sie die "
            "Datei in einer Minute erneut."
        ),
        "btn_phone": "📱 Meine Nummer senden",
    },
    # ---------------------------------------------------------------- Chinese
    "zh": {
        "greeting": (
            "👋 您好！我负责为招聘团队收集求职申请。\n\n"
            "两个简单步骤：\n"
            "1️⃣ 发送您的电话号码\n"
            "2️⃣ 以 {formats} 文件形式发送您的简历\n\n"
            "招聘人员会查看后与您联系。"
        ),
        "ask_phone": (
            "📱 请发送您的电话号码——点击下方按钮，或直接输入号码"
            "（例如：+998 90 123 45 67）。"
        ),
        "phone_saved": (
            "✅ 已记录：{phone}\n\n现在请以 {formats} 文件形式发送您的简历。"
        ),
        "need_phone_first": (
            "📱 为了把简历转交给招聘人员，我需要您的电话号码。请先发送号码。"
        ),
        "invalid_phone": (
            "🤔 这看起来不像电话号码。请再试一次，例如：+998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 谢谢，但我只能接收 {formats} 格式的简历文件。\n\n"
            "您发送的是「{filename}」。请将简历保存为 {formats} 后重新发送。"
        ),
        "photo_not_accepted": (
            "🙏 谢谢，但我无法接收简历的照片或截图。\n\n"
            "请以 {formats} 文件形式发送。在手机上：点击 📎 按钮，"
            "选择「文件」而不是「相册」。"
        ),
        "text_not_accepted": (
            "🙏 谢谢！请以 {formats} 附件形式发送简历，而不是消息文字。"
            "点击 📎 按钮并选择「文件」。"
        ),
        "media_not_accepted": (
            "🙏 谢谢，但我只接收 {formats} 文件形式的简历。"
            "请用 📎 按钮附上文件。"
        ),
        "received": (
            "✅ 谢谢！您的简历已发送给我们的招聘人员。\n\n"
            "如果合适，他们会通过 {phone} 与您联系。祝您好运！"
        ),
        "help": (
            "我为招聘团队收集简历。\n\n"
            "/start — 开始\n"
            "/phone — 修改电话号码\n\n"
            "请以 {formats} 文件形式发送简历。"
        ),
        "too_big": (
            "🙏 该文件超过 {max_mb} MB。请发送较小的 {formats} 文件。"
        ),
        "error": "⚠️ 我们这边出现了错误。请一分钟后重新发送文件。",
        "btn_phone": "📱 分享我的号码",
    },
    # ------------------------------------------------------------------ Hindi
    "hi": {
        "greeting": (
            "👋 नमस्ते! मैं हमारी भर्ती टीम के लिए आवेदन लेता हूँ।\n\n"
            "दो आसान कदम:\n"
            "1️⃣ अपना फ़ोन नंबर भेजें\n"
            "2️⃣ अपना रिज़्यूमे {formats} फ़ाइल के रूप में भेजें\n\n"
            "भर्ती अधिकारी उसे देखकर आपसे संपर्क करेंगे।"
        ),
        "ask_phone": (
            "📱 कृपया अपना फ़ोन नंबर भेजें — नीचे दिए बटन पर टैप करें या नंबर "
            "लिखें (उदाहरण: +998 90 123 45 67)।"
        ),
        "phone_saved": (
            "✅ दर्ज हो गया: {phone}\n\n"
            "अब कृपया अपना रिज़्यूमे {formats} फ़ाइल के रूप में भेजें।"
        ),
        "need_phone_first": (
            "📱 आपका रिज़्यूमे भर्ती अधिकारी तक पहुँचाने के लिए मुझे आपका "
            "फ़ोन नंबर चाहिए। कृपया पहले नंबर भेजें।"
        ),
        "invalid_phone": (
            "🤔 यह फ़ोन नंबर नहीं लगता। कृपया फिर कोशिश करें, "
            "उदाहरण: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 धन्यवाद, लेकिन मैं रिज़्यूमे केवल {formats} फ़ाइल के रूप में "
            "ले सकता हूँ।\n\n"
            "आपने «{filename}» भेजा है। कृपया रिज़्यूमे को {formats} में "
            "सहेजकर दोबारा भेजें।"
        ),
        "photo_not_accepted": (
            "🙏 धन्यवाद, लेकिन मैं रिज़्यूमे की फ़ोटो या स्क्रीनशॉट नहीं ले "
            "सकता।\n\n"
            "कृपया उसे {formats} फ़ाइल के रूप में भेजें। फ़ोन पर: 📎 बटन "
            "दबाकर «गैलरी» की जगह «फ़ाइल» चुनें।"
        ),
        "text_not_accepted": (
            "🙏 धन्यवाद! कृपया रिज़्यूमे को संदेश के टेक्स्ट के रूप में नहीं, "
            "बल्कि {formats} फ़ाइल अटैच करके भेजें। 📎 बटन दबाकर «फ़ाइल» चुनें।"
        ),
        "media_not_accepted": (
            "🙏 धन्यवाद, लेकिन मैं रिज़्यूमे केवल {formats} फ़ाइल के रूप में "
            "लेता हूँ। कृपया दस्तावेज़ को 📎 बटन से अटैच करें।"
        ),
        "received": (
            "✅ धन्यवाद! आपका रिज़्यूमे हमारे भर्ती अधिकारी को भेज दिया गया "
            "है।\n\n"
            "अगर आप उपयुक्त होंगे, तो वे {phone} पर आपसे संपर्क करेंगे। "
            "शुभकामनाएँ!"
        ),
        "help": (
            "मैं हमारी भर्ती टीम के लिए रिज़्यूमे इकट्ठा करता हूँ।\n\n"
            "/start — शुरू करें\n"
            "/phone — फ़ोन नंबर बदलें\n\n"
            "अपना रिज़्यूमे {formats} फ़ाइल के रूप में भेजें।"
        ),
        "too_big": (
            "🙏 यह फ़ाइल {max_mb} MB से बड़ी है। "
            "कृपया छोटी {formats} फ़ाइल भेजें।"
        ),
        "error": (
            "⚠️ हमारी तरफ़ कोई गड़बड़ी हुई। कृपया एक मिनट बाद फ़ाइल दोबारा "
            "भेजें।"
        ),
        "btn_phone": "📱 मेरा नंबर भेजें",
    },
    # ----------------------------------------------------------------- Korean
    "ko": {
        "greeting": (
            "👋 안녕하세요! 저는 채용팀을 위해 지원서를 접수합니다.\n\n"
            "간단한 두 단계:\n"
            "1️⃣ 전화번호를 보내주세요\n"
            "2️⃣ 이력서를 {formats} 파일로 보내주세요\n\n"
            "채용 담당자가 검토 후 연락드립니다."
        ),
        "ask_phone": (
            "📱 전화번호를 보내주세요 — 아래 버튼을 누르거나 번호를 "
            "입력하세요 (예: +998 90 123 45 67)."
        ),
        "phone_saved": (
            "✅ 저장했습니다: {phone}\n\n"
            "이제 이력서를 {formats} 파일로 보내주세요."
        ),
        "need_phone_first": (
            "📱 이력서를 채용 담당자에게 전달하려면 전화번호가 필요합니다. "
            "먼저 번호를 보내주세요."
        ),
        "invalid_phone": (
            "🤔 전화번호 형식이 아닌 것 같습니다. 다시 입력해 주세요. "
            "예: +998 90 123 45 67"
        ),
        "wrong_format": (
            "🙏 감사합니다. 다만 이력서는 {formats} 파일로만 받을 수 "
            "있습니다.\n\n"
            "보내주신 파일은 「{filename}」입니다. 이력서를 {formats} 형식으로 "
            "저장한 뒤 다시 보내주세요."
        ),
        "photo_not_accepted": (
            "🙏 감사합니다. 다만 이력서 사진이나 스크린샷은 받을 수 "
            "없습니다.\n\n"
            "{formats} 파일로 보내주세요. 휴대폰에서는 📎 버튼을 누르고 "
            "'갤러리' 대신 '파일'을 선택하세요."
        ),
        "text_not_accepted": (
            "🙏 감사합니다! 이력서를 메시지 본문이 아니라 {formats} 파일로 "
            "첨부해 보내주세요. 📎 버튼을 누르고 '파일'을 선택하세요."
        ),
        "media_not_accepted": (
            "🙏 감사합니다. 다만 이력서는 {formats} 파일로만 받습니다. "
            "📎 버튼으로 문서를 첨부해 주세요."
        ),
        "received": (
            "✅ 감사합니다! 이력서가 채용 담당자에게 전달되었습니다.\n\n"
            "적합한 경우 {phone} 번호로 연락드립니다. 행운을 빕니다!"
        ),
        "help": (
            "저는 채용팀을 위해 이력서를 모읍니다.\n\n"
            "/start — 시작\n"
            "/phone — 전화번호 변경\n\n"
            "이력서를 {formats} 파일로 보내주세요."
        ),
        "too_big": (
            "🙏 이 파일은 {max_mb} MB를 넘습니다. "
            "더 작은 {formats} 파일을 보내주세요."
        ),
        "error": (
            "⚠️ 저희 쪽에서 오류가 발생했습니다. 1분 후 파일을 다시 "
            "보내주세요."
        ),
        "btn_phone": "📱 내 번호 보내기",
    },
}

FALLBACK_LANG = "en"


def t(lang: str, key: str, **kwargs: object) -> str:
    """Translate `key` into `lang`, falling back to English."""
    bundle = MESSAGES.get(lang) or MESSAGES[FALLBACK_LANG]
    template = bundle.get(key) or MESSAGES[FALLBACK_LANG].get(key, key)
    try:
        return template.format(**kwargs)
    except (KeyError, IndexError):
        return template
