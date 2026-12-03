"""Recruiter- and owner-facing messages.

Kept separate from the candidate translations: this side is used by a handful
of colleagues rather than the public, so it ships in the three languages a
team in the region actually works in, and falls back to English otherwise.
"""

from __future__ import annotations

ADMIN_MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "claim_ok": (
            "✅ You are now the owner of this bot.\n\n"
            "Add a recruiter with /invite — it gives you a one-time link to "
            "send them. The ADMIN_SECRET is now spent and won't work again."
        ),
        "claim_taken": (
            "This bot already has an owner. Ask them to send you an invite link."
        ),
        "claim_disabled": (
            "Setup is disabled because ADMIN_SECRET is empty in the bot's .env."
        ),
        "claim_bad": "❌ Wrong secret.",
        "not_owner": "Only the bot owner can do that.",
        "invite_created": (
            "🎟 <b>Invite created</b>{note}\n\n"
            "Send this link to the recruiter:\n{link}\n\n"
            "Or they can send the bot this code:\n<code>{code}</code>\n\n"
            "Works once. Expires {expires}."
        ),
        "invite_created_nolink": (
            "🎟 <b>Invite created</b>{note}\n\n"
            "Ask the recruiter to open the bot and send:\n"
            "<code>/join {code}</code>\n\n"
            "Works once. Expires {expires}."
        ),
        "joined": (
            "✅ You're in — every CV that passes the filter now arrives here, "
            "with the candidate's phone number attached.\n\n"
            "/stats — numbers so far\n"
            "/leave — stop receiving CVs"
        ),
        "joined_group": (
            "✅ Done — every CV that passes the filter now arrives in this "
            "group, with the candidate's phone number attached."
        ),
        "already_member": "ℹ️ This chat already receives CVs.",
        "code_invalid": (
            "❌ That code isn't valid. Ask the owner for a new invite link."
        ),
        "code_used": (
            "❌ That invite has already been used. Ask the owner for a new one."
        ),
        "code_expired": (
            "❌ That invite has expired. Ask the owner for a new one."
        ),
        "code_revoked": (
            "❌ That invite was cancelled. Ask the owner for a new one."
        ),
        "throttled": (
            "⏳ Too many wrong codes. Please try again in about {minutes} minutes."
        ),
        "need_code": "Send the invite code like this:\n<code>/join RR-XXXX-XXXX</code>",
        "roster_header": "👥 <b>Recruiters</b> ({count})",
        "roster_empty": "No recruiters yet. Use /invite to add the first one.",
        "invites_header": "🎟 <b>Open invites</b> ({count})",
        "invites_empty": "No open invites. Use /invite to create one.",
        "revoked_ok": "✅ Removed {who} — they no longer receive CVs.",
        "revoke_missing": (
            "Not found. Check /recruiters, then use the chat id or @username."
        ),
        "revoke_usage": "Usage: <code>/revoke &lt;chat id or @username&gt;</code>",
        "left_ok": "✅ Stopped. This chat no longer receives CVs.",
        "not_member": "ℹ️ This chat wasn't receiving CVs.",
        "owner_help": (
            "<b>Owner commands</b>\n"
            "/invite [name] — one-time invite link for a recruiter\n"
            "/recruiters — who currently receives CVs\n"
            "/invites — invites not used yet\n"
            "/revoke &lt;id or @username&gt; — remove a recruiter\n"
            "/stats — numbers\n"
            "/whoami — this chat's id"
        ),
        "never": "never",
    },
    "ru": {
        "claim_ok": (
            "✅ Теперь вы владелец этого бота.\n\n"
            "Добавьте рекрутера командой /invite — она выдаёт одноразовую "
            "ссылку. ADMIN_SECRET больше не сработает."
        ),
        "claim_taken": (
            "У этого бота уже есть владелец. Попросите у него ссылку-приглашение."
        ),
        "claim_disabled": (
            "Настройка недоступна: в .env бота не задан ADMIN_SECRET."
        ),
        "claim_bad": "❌ Неверный секрет.",
        "not_owner": "Это может сделать только владелец бота.",
        "invite_created": (
            "🎟 <b>Приглашение создано</b>{note}\n\n"
            "Отправьте рекрутеру эту ссылку:\n{link}\n\n"
            "Или пусть пришлёт боту этот код:\n<code>{code}</code>\n\n"
            "Действует один раз. Истекает {expires}."
        ),
        "invite_created_nolink": (
            "🎟 <b>Приглашение создано</b>{note}\n\n"
            "Попросите рекрутера открыть бота и отправить:\n"
            "<code>/join {code}</code>\n\n"
            "Действует один раз. Истекает {expires}."
        ),
        "joined": (
            "✅ Готово — все резюме, прошедшие проверку, будут приходить сюда "
            "вместе с номером телефона кандидата.\n\n"
            "/stats — статистика\n"
            "/leave — перестать получать резюме"
        ),
        "joined_group": (
            "✅ Готово — все резюме, прошедшие проверку, будут приходить в эту "
            "группу вместе с номером телефона кандидата."
        ),
        "already_member": "ℹ️ Этот чат уже получает резюме.",
        "code_invalid": (
            "❌ Код недействителен. Попросите у владельца новую ссылку."
        ),
        "code_used": (
            "❌ Это приглашение уже использовано. Попросите новое."
        ),
        "code_expired": "❌ Срок приглашения истёк. Попросите новое.",
        "code_revoked": "❌ Приглашение отменено. Попросите новое.",
        "throttled": (
            "⏳ Слишком много неверных кодов. Попробуйте через {minutes} минут."
        ),
        "need_code": (
            "Отправьте код приглашения так:\n<code>/join RR-XXXX-XXXX</code>"
        ),
        "roster_header": "👥 <b>Рекрутеры</b> ({count})",
        "roster_empty": "Пока нет рекрутеров. Добавьте первого командой /invite.",
        "invites_header": "🎟 <b>Активные приглашения</b> ({count})",
        "invites_empty": "Активных приглашений нет. Создайте через /invite.",
        "revoked_ok": "✅ {who} удалён — резюме больше не приходят.",
        "revoke_missing": (
            "Не найдено. Посмотрите /recruiters и укажите id чата или @username."
        ),
        "revoke_usage": "Использование: <code>/revoke &lt;id чата или @username&gt;</code>",
        "left_ok": "✅ Остановлено. Этот чат больше не получает резюме.",
        "not_member": "ℹ️ Этот чат не получал резюме.",
        "owner_help": (
            "<b>Команды владельца</b>\n"
            "/invite [имя] — одноразовая ссылка для рекрутера\n"
            "/recruiters — кто получает резюме\n"
            "/invites — неиспользованные приглашения\n"
            "/revoke &lt;id или @username&gt; — удалить рекрутера\n"
            "/stats — статистика\n"
            "/whoami — id этого чата"
        ),
        "never": "никогда",
    },
    "uz": {
        "claim_ok": (
            "✅ Endi siz bu botning egasisiz.\n\n"
            "Rekruter qoʻshish uchun /invite buyrugʻidan foydalaning — u bir "
            "martalik havola beradi. ADMIN_SECRET endi ishlamaydi."
        ),
        "claim_taken": (
            "Bu botning egasi allaqachon bor. Undan taklif havolasini soʻrang."
        ),
        "claim_disabled": (
            "Sozlash mumkin emas: botning .env faylida ADMIN_SECRET koʻrsatilmagan."
        ),
        "claim_bad": "❌ Maxfiy soʻz xato.",
        "not_owner": "Buni faqat botning egasi qila oladi.",
        "invite_created": (
            "🎟 <b>Taklif yaratildi</b>{note}\n\n"
            "Rekruterga shu havolani yuboring:\n{link}\n\n"
            "Yoki u botga shu kodni yuborishi mumkin:\n<code>{code}</code>\n\n"
            "Bir marta ishlaydi. Muddati: {expires}."
        ),
        "invite_created_nolink": (
            "🎟 <b>Taklif yaratildi</b>{note}\n\n"
            "Rekruterdan botni ochib, shuni yuborishini soʻrang:\n"
            "<code>/join {code}</code>\n\n"
            "Bir marta ishlaydi. Muddati: {expires}."
        ),
        "joined": (
            "✅ Tayyor — tekshiruvdan oʻtgan barcha rezyumelar nomzodning "
            "telefon raqami bilan shu yerga keladi.\n\n"
            "/stats — statistika\n"
            "/leave — rezyume olishni toʻxtatish"
        ),
        "joined_group": (
            "✅ Tayyor — tekshiruvdan oʻtgan barcha rezyumelar nomzodning "
            "telefon raqami bilan shu guruhga keladi."
        ),
        "already_member": "ℹ️ Bu chat allaqachon rezyume qabul qilmoqda.",
        "code_invalid": (
            "❌ Bu kod yaroqsiz. Egasidan yangi taklif havolasini soʻrang."
        ),
        "code_used": (
            "❌ Bu taklif allaqachon ishlatilgan. Yangisini soʻrang."
        ),
        "code_expired": "❌ Taklif muddati tugagan. Yangisini soʻrang.",
        "code_revoked": "❌ Taklif bekor qilingan. Yangisini soʻrang.",
        "throttled": (
            "⏳ Juda koʻp xato kod kiritildi. {minutes} daqiqadan soʻng qayta "
            "urinib koʻring."
        ),
        "need_code": (
            "Taklif kodini shunday yuboring:\n<code>/join RR-XXXX-XXXX</code>"
        ),
        "roster_header": "👥 <b>Rekruterlar</b> ({count})",
        "roster_empty": "Hozircha rekruter yoʻq. Birinchisini /invite bilan qoʻshing.",
        "invites_header": "🎟 <b>Faol takliflar</b> ({count})",
        "invites_empty": "Faol taklif yoʻq. /invite bilan yarating.",
        "revoked_ok": "✅ {who} oʻchirildi — endi rezyume kelmaydi.",
        "revoke_missing": (
            "Topilmadi. /recruiters roʻyxatini koʻrib, chat id yoki @username "
            "kiriting."
        ),
        "revoke_usage": "Qoʻllanishi: <code>/revoke &lt;chat id yoki @username&gt;</code>",
        "left_ok": "✅ Toʻxtatildi. Bu chat endi rezyume qabul qilmaydi.",
        "not_member": "ℹ️ Bu chat rezyume qabul qilmagan.",
        "owner_help": (
            "<b>Ega buyruqlari</b>\n"
            "/invite [ism] — rekruter uchun bir martalik havola\n"
            "/recruiters — kim rezyume olmoqda\n"
            "/invites — ishlatilmagan takliflar\n"
            "/revoke &lt;id yoki @username&gt; — rekruterni oʻchirish\n"
            "/stats — statistika\n"
            "/whoami — shu chatning id raqami"
        ),
        "never": "muddatsiz",
    },
}

ADMIN_FALLBACK = "en"


def at(lang: str, key: str, **kwargs: object) -> str:
    """Translate an admin string, falling back to English."""
    bundle = ADMIN_MESSAGES.get(lang) or ADMIN_MESSAGES[ADMIN_FALLBACK]
    template = bundle.get(key) or ADMIN_MESSAGES[ADMIN_FALLBACK].get(key, key)
    try:
        return template.format(**kwargs)
    except (KeyError, IndexError):
        return template


def admin_lang(lang: str) -> str:
    """Narrow a detected language to one the admin side actually ships."""
    return lang if lang in ADMIN_MESSAGES else ADMIN_FALLBACK
