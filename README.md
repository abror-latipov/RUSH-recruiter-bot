# Rush Recruiter Bot

A Telegram bot that collects CVs for your recruiters.

1. The candidate picks a language: **Oʻzbekcha** or **Русский**.
2. They share their phone number (button, or typed).
3. They send their CV as a **PDF or DOCX** file. Photos, videos and other
   file types are politely refused.
4. The bot sends the file to the recruiters' chat with the candidate's name,
   phone, username and the time.

If a candidate sends the CV before the phone number, the bot keeps the file and
sends it as soon as the number arrives.

Nothing is stored on disk: no database, no volume. If the bot restarts, a
candidate who was halfway through is simply asked again for what is missing.

## Deploy on Railway

**1. Variables.** Railway → your service → **Variables**:

| Variable | Value |
| --- | --- |
| `BOT_TOKEN` | The token from [@BotFather](https://t.me/BotFather). Paste it bare, no quotes. |
| `RECRUITER_CHAT_ID` | The chat that receives CVs. Leave empty for now; step 3 gets it. |

Variables from older versions of this bot (`USE_WEBHOOK`, `DB_PATH`,
`ADMIN_SECRET`, `OWNER_IDS`, `WEBHOOK_URL`, …) are no longer used and can be
deleted. So can the volume and the generated domain.

**2. Deploy.** Railway finds the `Dockerfile` by itself.

**3. Connect the recruiters' chat.**

- **A group** (several recruiters): add the bot to the group. It posts the
  group's ID there. Put that ID in `RECRUITER_CHAT_ID` and redeploy.
- **One person**: that person opens the bot, presses Start, and sends `/id`.
  Put the number it replies with in `RECRUITER_CHAT_ID` and redeploy.

Several chats can receive CVs: separate the IDs with commas.

**4. Test.** Open the bot as a candidate and send `/start`.

## Reading the logs

Normal lines are plain; only real problems are red. When something is wrong,
the log says what to do:

| Red line starts with | Meaning |
| --- | --- |
| `BOT_TOKEN is not set` | Add the variable in Railway. |
| `Telegram rejected BOT_TOKEN` | The token is wrong or was revoked. Copy it again from @BotFather. |
| `Another copy of this bot is running` | The same token is running somewhere else, often on your own computer. Stop that copy. Only one can work at a time. |
| `The bot cannot reach recruiter chat` | The bot is not in that group, or the ID is wrong. Send `/id` in the group to check. |
| `RECRUITER_CHAT_ID is not set` | A candidate sent a CV but there is nowhere to deliver it yet (step 3). |

A healthy start looks like this:

```
INFO    Starting...
INFO    Bot @your_bot is connected to Telegram.
INFO    CVs will go to 'Recruiters' (ID -1001234567890).
```

## Run on your own computer

Only for testing, and **stop the Railway deployment first**: Telegram allows one
running copy per token.

```bash
pip install -r requirements.txt
BOT_TOKEN=123456:your-token RECRUITER_CHAT_ID=-1001234567890 python bot.py
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Files

- `bot.py`: everything the bot does
- `texts.py`: everything the bot says (Uzbek, Russian). Edit wording here.
