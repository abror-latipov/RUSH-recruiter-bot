FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY rush_bot ./rush_bot

# Phone numbers and the submission log live here — mount a volume.
VOLUME ["/app/data"]
ENV DB_PATH=/app/data/bot.sqlite3

RUN useradd --create-home --uid 10001 bot && chown -R bot:bot /app
USER bot

CMD ["python", "-m", "rush_bot.main"]
