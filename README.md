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
- **Recruiters let themselves in, by invitation only.** You run `/invite` and
  get a one-time link. The recruiter taps it and starts receiving CVs. Each
  code works once, expires, and is recorded against the person who used it, so
  `/recruiters` always answers "who can see our candidates?" and `/revoke`
  answers it differently. No shared password that leaks and never rotates.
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

**4. Claim the bot.** Open it in Telegram and send, once:

```
/claim your-admin-secret
```

You're now the owner. The secret stops working from this moment, so it can't
be reused or leaked into someone else's hands. (Prefer not to use a secret at
all? Send `/whoami`, put the user id it reports in `OWNER_IDS`, restart.)

**5. Invite your recruiters.**

```
/invite Nigora
```

You get back a one-time `t.me` link. Send it to her; she taps it and is in.
For a team group instead: add the bot to the group and send `/join RR-XXXX-XXXX`
there. Repeat per recruiter — every one of them receives every CV that passes
the filter.

That's it — send the bot a `.jpg` and then a `.pdf` to see both paths.

### Managing access

```
/invite [name]                  one-time invite link
/invites                        codes issued but not yet used
/recruiters                     who receives CVs, and who invited them
/revoke <id | @username>        remove a recruiter
/revoke RR-XXXX-XXXX            cancel an invite before it is used
/leave                          a recruiter opts themselves out
```

## Configuration

Everything lives in `.env` (see `.env.example`). Real environment variables
override the file, so systemd or Docker settings win.

| Variable | Default | What it does |
| --- | --- | --- |
| `BOT_TOKEN` | *required* | Token from @BotFather |
| `OWNER_IDS` | *empty* | Telegram user ids who may invite and revoke |
| `ADMIN_SECRET` | *empty* | One-time `/claim` secret; dead once an owner exists |
| `RECRUITER_CHAT_IDS` | *empty* | Chat ids that always receive CVs, bypassing invites |
| `INVITE_TTL_HOURS` | `168` | Invite lifetime; `0` for no expiry |
| `MAX_CODE_ATTEMPTS` | `5` | Wrong codes allowed per person per window |
| `CODE_ATTEMPT_WINDOW_MINUTES` | `30` | That window |
| `ACCEPTED_EXTENSIONS` | `.pdf,.docx` | Formats to accept |
| `VERIFY_CONTENT` | `true` | Also check the file's first bytes against its extension |
| `REQUIRE_PHONE` | `true` | Demand a phone number before forwarding |
| `MAX_FILE_MB` | `20` | Size ceiling (Telegram caps bot downloads at 20 MB) |
| `DEFAULT_LANG` | `en` | Used when neither the message nor the locale says |
| `TIMEZONE` | `Asia/Tashkent` | Timezone on the recruiter's card |
| `DB_PATH` | `data/bot.sqlite3` | Database location — on Railway, put it inside the volume |
| `USE_WEBHOOK` | `auto` | `false` forces long polling |
| `WEBHOOK_URL` | *auto* | Public base URL; found by itself on Railway/Render |
| `WEBHOOK_SECRET` | *derived* | Echoed back by Telegram, so forged updates are rejected |
| `PORT` | `8080` | Set by the platform |
| `LOG_LEVEL` | `INFO` | |

## Commands

**Candidates:** `/start`, `/phone` (change number), `/help`.

**Recruiters:** `/join <code>`, `/stats`, `/leave`, `/whoami`.

**Owner:** `/claim <secret>` (once), `/invite`, `/invites`, `/recruiters`,
`/revoke`, `/admin` for the list.

Owner and recruiter messages come in English, Russian and Uzbek, picked from
the person's Telegram language.

## Deploy on Railway

Push the repo to GitHub, then in Railway: **New Project → Deploy from GitHub
repo**. Railway picks up the `Dockerfile` and `railway.toml` on its own.

**1. Add a volume — do this first.** Railway's filesystem is wiped on every
deploy. Without a volume you lose your owner, your recruiters and every stored
phone number each time you push, and nothing tells you until CVs stop
arriving. In the service: **Settings → Volumes → Add volume**, mount path
`/app/data`. The bot logs a loud warning if you forget.

**2. Set variables** (Settings → Variables):

```
BOT_TOKEN=123456:your-token
ADMIN_SECRET=something-random
DB_PATH=/app/data/bot.sqlite3
```

**3. Generate a domain.** Settings → Networking → **Generate Domain**. The bot
detects `RAILWAY_PUBLIC_DOMAIN` and switches from polling to a webhook by
itself — no URL to configure. Telegram then pushes updates instead of the bot
asking for them every second, which is cheaper on an hourly-billed box. Skip
this step and it falls back to polling, which works fine too.

**4. Deploy**, then open the bot in Telegram and `/claim your-admin-secret`.

Notes specific to Railway:

- **Keep replicas at 1.** `railway.toml` pins it. Telegram allows one
  poller/webhook per token; a second replica silently eats updates.
- **Don't set a healthcheck path.** In webhook mode the bot answers only on its
  secret update path, so a check on `/` returns 404 and Railway would restart
  it forever.
- Belt and braces: putting `OWNER_IDS` and `RECRUITER_CHAT_IDS` in Railway's
  variables means access survives even if the database is lost.
- The container drops to an unprivileged user, and the entrypoint hands the
  mounted volume over to it first — Railway mounts volumes as root.

## Running on your own server

A systemd unit is in `deploy/rush-recruiter-bot.service` — copy it to
`/etc/systemd/system/`, adjust the paths, then `systemctl enable --now
rush-recruiter-bot`. Long polling is the right mode here: no public URL, no
TLS certificate, nothing to expose. Only one instance may poll a token at a
time; a second one fails with a conflict.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

188 tests, no network needed: the file-type gate, phone parsing, every
language, invite-code rules (single use, expiry, revocation, brute-force
throttling, owner-only commands), deployment config, and the full handler
flows against a fake Telegram layer.

## Notes

- **The token is a password.** It lives in `.env`, which `.gitignore` excludes.
  If a token is ever pasted somewhere public, revoke it in @BotFather and put
  the new one in `.env`.
- Files are passed on by Telegram `file_id` — the bot re-sends the original
  without storing CVs on disk. With `VERIFY_CONTENT=true` a file is downloaded
  to memory to check its header, and discarded.
- SQLite keeps candidate phone numbers. That is personal data: back the file up
  with care, and delete it when you no longer need it. `/recruiters` tells you
  who currently has access to it.
- An invite link is a key. It works once, but anyone who sees it before the
  intended recruiter can use it, so send it directly to the person — then
  `/invites` will show it as still open, and `/revoke` cancels it.
- The bot does not open or scan CV contents. Recruiters should still treat
  attachments from strangers as untrusted.

## Layout

```
rush_bot/
  config.py       .env + environment loading
  langdetect.py   which language to answer in
  i18n.py         the 17 candidate translations
  admin_i18n.py   owner/recruiter strings (en, ru, uz)
  vetting.py      file-type gate, phone parsing   (pure functions)
  invites.py      invite-code generation/parsing  (pure functions)
  storage.py      SQLite: candidates, owners, invites, recruiters, log
  handlers.py     candidate, recruiter and owner flows
  main.py         handler wiring, long polling
tests/            161 tests
deploy/          systemd unit
```

MIT licensed.
