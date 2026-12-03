FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DB_PATH=/app/data/bot.sqlite3

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY rush_bot ./rush_bot
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Phone numbers, owners and recruiters live in /app/data. Attach a volume to
# it, or they are lost whenever the container is replaced:
#   Railway  -> Settings > Volumes, mount path /app/data
#   Docker   -> docker run -v ./data:/app/data ...
# No VOLUME instruction here on purpose: Railway rejects it at build
# validation, and it buys nothing a mount doesn't already give.

RUN useradd --create-home --uid 10001 bot && chown -R bot:bot /app

# Starts as root only long enough to make a freshly mounted volume writable
# (Railway and friends mount them owned by root), then drops to `bot`.
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["python", "-m", "rush_bot.main"]
