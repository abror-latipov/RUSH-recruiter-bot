#!/bin/sh
# Make the data directory writable, then run the bot as an unprivileged user.
#
# Platforms like Railway mount a volume owned by root. A container that is
# already non-root cannot write to it, so the bot would crash on first write.
# Starting as root lets us hand the directory over, then drop privileges.
set -e

DATA_DIR="$(dirname "${DB_PATH:-/app/data/bot.sqlite3}")"
mkdir -p "$DATA_DIR" 2>/dev/null || true

if [ "$(id -u)" = "0" ]; then
    chown -R bot:bot "$DATA_DIR" 2>/dev/null || true
    exec setpriv --reuid=bot --regid=bot --init-groups "$@"
fi

exec "$@"
