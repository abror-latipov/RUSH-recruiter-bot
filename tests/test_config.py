"""Deployment configuration: polling vs webhook, and the storage warning."""

from __future__ import annotations

import logging
import re

import pytest

from rush_bot.config import load_settings
from rush_bot.main import _warn_about_ephemeral_storage

TOKEN = "123456:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"

# Every variable load_settings() reads, so one test can't leak into another.
ENV_VARS = (
    "BOT_TOKEN", "USE_WEBHOOK", "WEBHOOK_URL", "WEBHOOK_SECRET", "PORT",
    "RAILWAY_PUBLIC_DOMAIN", "RENDER_EXTERNAL_HOSTNAME", "RAILWAY_ENVIRONMENT",
    "RAILWAY_VOLUME_MOUNT_PATH", "RENDER", "DYNO", "FLY_APP_NAME",
    "DB_PATH", "OWNER_IDS", "RECRUITER_CHAT_IDS", "ADMIN_SECRET",
)


@pytest.fixture
def env(monkeypatch):
    for var in ENV_VARS:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("BOT_TOKEN", TOKEN)
    return monkeypatch


def _load():
    return load_settings(None)   # None = don't read a .env file


# ------------------------------------------------------------ mode selection

def test_long_polling_by_default(env):
    s = _load()
    assert s.use_webhook is False
    assert s.webhook_url == ""


def test_railway_domain_switches_to_webhook(env):
    env.setenv("RAILWAY_PUBLIC_DOMAIN", "rush-bot-production.up.railway.app")
    s = _load()
    assert s.use_webhook is True
    assert s.full_webhook_url.startswith(
        "https://rush-bot-production.up.railway.app/tg/"
    )


def test_render_hostname_also_works(env):
    env.setenv("RENDER_EXTERNAL_HOSTNAME", "rush-bot.onrender.com")
    assert _load().webhook_url == "https://rush-bot.onrender.com"


def test_explicit_webhook_url_wins(env):
    env.setenv("RAILWAY_PUBLIC_DOMAIN", "ignored.up.railway.app")
    env.setenv("WEBHOOK_URL", "https://jobs.example.uz")
    assert _load().webhook_url == "https://jobs.example.uz"


def test_bare_hostname_gets_https(env):
    env.setenv("WEBHOOK_URL", "jobs.example.uz")
    assert _load().webhook_url == "https://jobs.example.uz"


def test_trailing_slash_does_not_double_up(env):
    env.setenv("WEBHOOK_URL", "https://jobs.example.uz/")
    assert "//tg/" not in _load().full_webhook_url


@pytest.mark.parametrize("value", ["false", "0", "no", "off", "FALSE"])
def test_use_webhook_false_forces_polling(env, value):
    env.setenv("RAILWAY_PUBLIC_DOMAIN", "rush-bot.up.railway.app")
    env.setenv("USE_WEBHOOK", value)
    assert _load().use_webhook is False


def test_port_comes_from_the_platform(env):
    env.setenv("PORT", "4567")
    assert _load().port == 4567
    assert _load().port != 8080


# ---------------------------------------------------------- webhook secrecy

def test_webhook_path_is_stable_for_a_token(env):
    first = _load().webhook_path
    assert _load().webhook_path == first, "path must survive a restart"
    assert TOKEN not in first, "the token must not leak into the URL"


def test_webhook_path_differs_between_bots(env):
    a = _load().webhook_path
    env.setenv("BOT_TOKEN", "999999:BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB")
    assert _load().webhook_path != a


def test_webhook_secret_is_valid_for_telegram(env):
    secret = _load().webhook_secret
    # Telegram accepts 1-256 characters of A-Z a-z 0-9 _ - only.
    assert 1 <= len(secret) <= 256
    assert re.fullmatch(r"[A-Za-z0-9_-]+", secret)
    assert TOKEN not in secret


def test_webhook_secret_can_be_overridden(env):
    env.setenv("WEBHOOK_SECRET", "my-own-secret_123")
    assert _load().webhook_secret == "my-own-secret_123"


def test_webhook_secret_is_stable_across_restarts(env):
    assert _load().webhook_secret == _load().webhook_secret


# --------------------------------------------------- ephemeral disk warning

def test_warns_when_database_would_be_wiped(env, caplog):
    env.setenv("RAILWAY_ENVIRONMENT", "production")
    env.setenv("DB_PATH", "data/bot.sqlite3")
    with caplog.at_level(logging.WARNING):
        _warn_about_ephemeral_storage(_load())
    assert "WIPED" in caplog.text
    assert "Railway" in caplog.text


def test_no_warning_when_database_is_on_a_volume(env, caplog):
    env.setenv("RAILWAY_ENVIRONMENT", "production")
    env.setenv("RAILWAY_VOLUME_MOUNT_PATH", "/app/data")
    env.setenv("DB_PATH", "/app/data/bot.sqlite3")
    with caplog.at_level(logging.WARNING):
        _warn_about_ephemeral_storage(_load())
    assert "WIPED" not in caplog.text


def test_nested_path_inside_a_volume_counts_as_persistent(env, caplog):
    env.setenv("RAILWAY_ENVIRONMENT", "production")
    env.setenv("RAILWAY_VOLUME_MOUNT_PATH", "/app/data")
    env.setenv("DB_PATH", "/app/data/db/bot.sqlite3")
    with caplog.at_level(logging.WARNING):
        _warn_about_ephemeral_storage(_load())
    assert "WIPED" not in caplog.text


def test_a_volume_elsewhere_does_not_count(env, caplog):
    env.setenv("RAILWAY_ENVIRONMENT", "production")
    env.setenv("RAILWAY_VOLUME_MOUNT_PATH", "/mnt/uploads")
    env.setenv("DB_PATH", "/app/data/bot.sqlite3")
    with caplog.at_level(logging.WARNING):
        _warn_about_ephemeral_storage(_load())
    assert "WIPED" in caplog.text


@pytest.mark.parametrize(
    "var,platform",
    [("RENDER", "Render"), ("DYNO", "Heroku"), ("FLY_APP_NAME", "Fly.io")],
)
def test_other_ephemeral_platforms_are_detected(env, caplog, var, platform):
    env.setenv(var, "1")
    with caplog.at_level(logging.WARNING):
        _warn_about_ephemeral_storage(_load())
    assert platform in caplog.text


def test_silent_on_a_normal_server(env, caplog):
    with caplog.at_level(logging.WARNING):
        _warn_about_ephemeral_storage(_load())
    assert caplog.text == ""


# ------------------------------------------------------------ sanity checks

def test_missing_token_is_a_clear_error(monkeypatch):
    for var in ENV_VARS:
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(SystemExit, match="BOT_TOKEN"):
        _load()


def test_bad_owner_id_is_a_clear_error(env):
    env.setenv("OWNER_IDS", "not-a-number")
    with pytest.raises(SystemExit, match="OWNER_IDS"):
        _load()
