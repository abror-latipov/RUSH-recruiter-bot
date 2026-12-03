FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot.py texts.py ./

# The bot writes nothing to disk, so it can run as the built-in
# unprivileged user. No volume, no entrypoint script.
USER nobody

CMD ["python", "bot.py"]
