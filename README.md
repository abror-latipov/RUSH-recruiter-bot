# Rush Recruiter Bot

A Telegram buffer between job candidates and your recruiter.

Candidates send whatever they have. The bot takes only **PDF** and **DOCX**,
refuses everything else politely **in the language the candidate wrote in**,
and forwards the accepted file to the recruiter with the candidate's phone
number attached. The recruiter never sees screenshots, `.zip` files, pasted
text, or a CV with no way to call the person back.

```
candidate                        bot                         recruiter
   │                              │                              │
   ├─ /start ────────────────────▶│                              │
   │◀──────── asks for phone ─────┤                              │
   ├─ 📱 +998 90 123 45 67 ──────▶│  (stored)                    │
   ├─ 🖼 screenshot.jpg ──────────▶│                              │
   │◀─ "only PDF/DOCX, use 📎 →   │   nothing forwarded          │
   │    File not Gallery" (uz) ───┤                              │
   ├─ 📄 Dilnoza_CV.pdf ─────────▶│──── file + 📱 + name + @ ───▶│
   │◀──────── "sent, good luck" ──┤                              │
```

## What it does

- **Phone first.** Asks every candidate for a number via Telegram's
  share-contact button, or accepts a typed one. Nothing reaches the recruiter
  without it. If a CV arrives before the number, the bot holds the file and
  sends it on by itself once the number arrives — the candidate never uploads
  twice.
- **Format gate.** Only `.pdf` and `.docx` pass (configurable). Checked by
  extension *and* by the file's first bytes, so `virus.exe` renamed to
  `cv.pdf` is refused instead of landing in the recruiter's chat.
- **Answers in the candidate's language.** 17 languages: English, Russian,
  Uzbek, Kazakh, Kyrgyz, Tajik, Turkish, Azerbaijani, Ukrainian, Arabic,
  Persian, Spanish, French, German, Chinese, Hindi, Korean. The language is
  taken from the message itself, falling back to the candidate's Telegram
  locale.
- **One clear card per CV** for the recruiter: the file, plus name, phone,
  `@username`, user id and timestamp.
- **Several recruiters, or a group.** Any number of chats can receive CVs.
- **Audit log.** Every submission — accepted or refused, and why — in SQLite.

## Setup

**1. Get a token.** Talk to [@BotFather](https://t.me/BotFather) → `/newbot`.
In `/mybots → your bot → Bot Settings`, turn **Group Privacy** *off* if you
want the bot to work inside a recruiters' group.

**2. Configure.**

```bash
git clone https://github.com/<you>/rush-recruiter-bot.git
cd rush-recruiter-bot
cp .env.example .env
```

Edit `.env`: put your token in `BOT_TOKEN` and pick a random `ADMIN_SECRET`.
Leave `RECRUITER_CHAT_IDS` empty for now.

**3. Run.**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m rush_bot.main
```

or with Docker:

```bash
docker compose up -d --build
```

**4. Point it at the recruiter.** With the bot running, the recruiter opens it
in Telegram and sends:

```
/register your-admin-secret
```

From then on every accepted CV lands in that chat. To use a team group
instead: add the bot to the group and send the same command there. Repeat for
as many recruiters as you like; `/unregister` stops it.

That's it — send the bot a `.jpg` and then a `.pdf` to see both paths.

## Configuration

Everything lives in `.env` (see `.env.example`). Real environment variables
override the file, so systemd or Docker settings win.

| Variable | Default | What it does |
| --- | --- | --- |
| `BOT_TOKEN` | *required* | Token from @BotFather |
| `RECRUITER_CHAT_IDS` | *empty* | Chat ids that receive CVs, comma-separated. Optional if you use `/register` |
| `ADMIN_SECRET` | *empty* | Secret for `/register`. Registration is off while this is empty |
| `ACCEPTED_EXTENSIONS` | `.pdf,.docx` | Formats to accept |
| `VERIFY_CONTENT` | `true` | Also check the file's first bytes against its extension |
| `REQUIRE_PHONE` | `true` | Demand a phone number before forwarding |
| `MAX_FILE_MB` | `20` | Size ceiling (Telegram caps bot downloads at 20 MB) |
| `DEFAULT_LANG` | `en` | Used when neither the message nor the locale says |
| `TIMEZONE` | `Asia/Tashkent` | Timezone on the recruiter's card |
| `DB_PATH` | `data/bot.sqlite3` | Where phone numbers and the log live |

## Commands

**Candidates:** `/start`, `/phone` (change number), `/help`.

**Recruiters:** `/register <secret>`, `/unregister`, `/whoami` (shows this
chat's id), `/stats`.

## Running on a server

A systemd unit is in `deploy/rush-recruiter-bot.service` — copy it to
`/etc/systemd/system/`, adjust the paths, then `systemctl enable --now
rush-recruiter-bot`. Only one instance may poll a token at a time; a second
one will fail with a conflict.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

116 tests, no network needed: the file-type gate, phone parsing, every
language, and the full handler flows against a fake Telegram layer.

## Notes

- **The token is a password.** It lives in `.env`, which `.gitignore` excludes.
  If a token is ever pasted somewhere public, revoke it in @BotFather and put
  the new one in `.env`.
- Files are passed on by Telegram `file_id` — the bot re-sends the original
  without storing CVs on disk. With `VERIFY_CONTENT=true` a file is downloaded
  to memory to check its header, and discarded.
- SQLite keeps candidate phone numbers. That is personal data: back the file up
  with care, and delete it when you no longer need it.
- The bot does not open or scan CV contents. Recruiters should still treat
  attachments from strangers as untrusted.

## Layout

```
rush_bot/
  config.py      .env + environment loading
  langdetect.py  which language to answer in
  i18n.py        the 17 translations
  vetting.py     file-type gate, phone parsing  (pure functions)
  storage.py     SQLite: candidates, recruiters, submission log
  handlers.py    candidate and recruiter flows
  main.py        handler wiring, long polling
tests/           116 tests
deploy/          systemd unit
```

MIT licensed.
