"""Invite codes: parsing, and the access rules around redeeming them."""

from __future__ import annotations

import time
from dataclasses import replace

import pytest

from rush_bot import handlers
from rush_bot.invites import deep_link, looks_like_code, new_code, normalize_code
from tests.conftest import (
    FakeChat,
    FakeContext,
    FakeDocument,
    FakeMessage,
    FakeUpdate,
    FakeUser,
)

OWNER = 7


# ------------------------------------------------------------------- parsing

def test_new_code_is_canonical_and_unambiguous():
    code = new_code()
    assert code.startswith("RR-")
    assert len(code) == 12                       # RR-XXXX-XXXX
    assert normalize_code(code) == code
    body = code.replace("RR-", "").replace("-", "")
    assert not set(body) & set("01OIL")          # no look-alike characters


def test_codes_do_not_repeat():
    assert len({new_code() for _ in range(500)}) == 500


@pytest.mark.parametrize(
    "raw",
    [
        "RR-7F3K-9QD2",
        "rr-7f3k-9qd2",
        "RR7F3K9QD2",
        "7F3K9QD2",
        "  RR-7F3K-9QD2  ",
        "RR 7F3K 9QD2",
        "join_RR-7F3K-9QD2",
        "/join RR-7F3K-9QD2",
    ],
)
def test_normalize_code_accepts_human_variants(raw):
    assert normalize_code(raw) == "RR-7F3K-9QD2"


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "",
        "hello",
        "RR-7F3K",                    # too short
        "RR-7F3K-9QD2X",              # too long
        "RR-7F3K-9QD0",               # contains an excluded character
        "RR-7F3K-9QDI",
        "+998901234567",              # a phone number is not a code
        "Dilnoza Karimova, Python",
    ],
)
def test_normalize_code_rejects(raw):
    assert normalize_code(raw) is None
    assert looks_like_code(raw) is False


def test_deep_link():
    assert deep_link("rush_bot", "RR-AAAA-BBBB") == (
        "https://t.me/rush_bot?start=join_RR-AAAA-BBBB"
    )
    assert deep_link("@rush_bot", "RR-AAAA-BBBB").startswith("https://t.me/rush_bot?")
    assert deep_link(None, "RR-AAAA-BBBB") is None


# ------------------------------------------------------------------ fixtures

@pytest.fixture
def owner_ctx(settings, storage, bot) -> FakeContext:
    """A context whose only recruiter route is whatever gets registered."""
    return FakeContext(
        replace(settings, recruiter_chat_ids=[], owner_ids=[OWNER]), storage, bot
    )


def _chat_update(chat_id: int, user_id: int, chat_type: str = "private", **msg):
    return FakeUpdate(
        effective_message=FakeMessage(**msg),
        effective_user=FakeUser(id=user_id, language_code="en"),
        effective_chat=FakeChat(id=chat_id, type=chat_type),
    )


async def _mint(ctx, note: str = "") -> str:
    ctx.args = note.split() if note else []
    await handlers.invite(_chat_update(OWNER, OWNER), ctx)
    return ctx.application.bot_data["storage"].list_open_invites()[-1]["code"]


def _last(update) -> str:
    return update.effective_message.replies[-1]["text"]


# ----------------------------------------------------------- redeeming rules

async def test_expired_code_is_refused(owner_ctx, storage):
    storage.create_invite(
        "RR-AAAA-BBBB", created_by=OWNER, expires_at=int(time.time()) - 60
    )
    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text="RR-AAAA-BBBB")
    assert "expired" in _last(u)
    assert storage.recruiter_chat_ids() == []


async def test_revoked_code_is_refused(owner_ctx, storage):
    code = await _mint(owner_ctx)
    assert storage.revoke_invite(code) is True

    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text=code)
    assert "cancelled" in _last(u)
    assert storage.recruiter_chat_ids() == []


async def test_owner_can_revoke_an_unused_code_by_command(owner_ctx, storage):
    code = await _mint(owner_ctx)
    owner_ctx.args = [code]
    u = _chat_update(OWNER, OWNER)
    await handlers.revoke(u, owner_ctx)
    assert storage.list_open_invites() == []
    assert code in _last(u)


async def test_unknown_code_is_refused_and_counted(owner_ctx, storage):
    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text="RR-ZZZZ-ZZZZ")
    assert "isn't valid" in _last(u)
    assert storage.recent_redeem_attempts(99, 3600) == 1


async def test_brute_force_is_throttled(owner_ctx, storage, settings):
    for _ in range(settings.max_code_attempts):
        u = _chat_update(99, 99)
        await handlers.join(u, owner_ctx, code_text="RR-ZZZZ-ZZZZ")

    # A real code offered after too many misses is refused too.
    code = await _mint(owner_ctx)
    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text=code)
    assert "Too many wrong codes" in _last(u)
    assert storage.recruiter_chat_ids() == []

    # A different person is unaffected.
    other = _chat_update(100, 100)
    await handlers.join(other, owner_ctx, code_text=code)
    assert storage.recruiter_chat_ids() == [100]


async def test_successful_join_clears_the_attempt_counter(owner_ctx, storage):
    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text="RR-ZZZZ-ZZZZ")
    assert storage.recent_redeem_attempts(99, 3600) == 1

    code = await _mint(owner_ctx)
    await handlers.join(_chat_update(99, 99), owner_ctx, code_text=code)
    assert storage.recent_redeem_attempts(99, 3600) == 0


async def test_already_registered_chat_does_not_burn_the_code(owner_ctx, storage):
    code = await _mint(owner_ctx)
    storage.add_recruiter(99, "Already here")

    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text=code)
    assert "already receives CVs" in _last(u)
    assert storage.get_invite(code)["used_at"] is None   # still usable elsewhere


async def test_missing_code_explains_the_format(owner_ctx):
    u = _chat_update(99, 99)
    await handlers.join(u, owner_ctx, code_text="")
    assert "RR-XXXX-XXXX" in _last(u)


# ------------------------------------------------------------- entry points

async def test_deep_link_through_start(owner_ctx, storage):
    code = await _mint(owner_ctx)
    u = _chat_update(99, 99, text=f"/start join_{code}")
    owner_ctx.args = [f"join_{code}"]
    await handlers.start(u, owner_ctx)
    assert storage.recruiter_chat_ids() == [99]
    assert "You're in" in _last(u)


async def test_pasted_bare_code_is_recognised(owner_ctx, storage):
    code = await _mint(owner_ctx)
    u = _chat_update(99, 99, text=code)
    await handlers.text_received(u, owner_ctx)
    assert storage.recruiter_chat_ids() == [99]


async def test_a_normal_candidate_message_is_not_mistaken_for_a_code(
    owner_ctx, storage
):
    u = _chat_update(99, 99, text="Salom, ishga kirmoqchiman")
    await handlers.text_received(u, owner_ctx)
    assert storage.recruiter_chat_ids() == []     # no accidental access


async def test_group_can_join(owner_ctx, storage):
    code = await _mint(owner_ctx)
    u = FakeUpdate(
        effective_message=FakeMessage(),
        effective_user=FakeUser(id=99, language_code="en"),
        effective_chat=FakeChat(id=-1001234567890, type="supergroup", title="Hiring"),
    )
    await handlers.join(u, owner_ctx, code_text=code)
    assert storage.recruiter_chat_ids() == [-1001234567890]
    assert "this group" in _last(u)
    assert storage.list_recruiters()[0]["title"] == "Hiring"


# -------------------------------------------------------------- end to end

async def test_a_joined_recruiter_actually_receives_cvs(owner_ctx, storage, bot):
    code = await _mint(owner_ctx, "Nigora")
    await handlers.join(_chat_update(99, 99), owner_ctx, code_text=code)

    storage.upsert_candidate(42, phone="+998901112233")
    u = FakeUpdate(
        effective_message=FakeMessage(document=FakeDocument("cv.pdf", "application/pdf")),
        effective_user=FakeUser(id=42),
        effective_chat=FakeChat(id=42),
    )
    await handlers.document_received(u, owner_ctx)

    assert [d["chat_id"] for d in bot.sent_documents] == [99]
    assert "+998901112233" in bot.sent_documents[0]["caption"]


async def test_revoked_recruiter_stops_receiving_cvs(owner_ctx, storage, bot):
    code = await _mint(owner_ctx)
    await handlers.join(_chat_update(99, 99), owner_ctx, code_text=code)

    owner_ctx.args = ["99"]
    await handlers.revoke(_chat_update(OWNER, OWNER), owner_ctx)
    assert storage.recruiter_chat_ids() == []

    storage.upsert_candidate(42, phone="+998901112233")
    u = FakeUpdate(
        effective_message=FakeMessage(document=FakeDocument("cv.pdf", "application/pdf")),
        effective_user=FakeUser(id=42),
        effective_chat=FakeChat(id=42),
    )
    await handlers.document_received(u, owner_ctx)
    assert bot.sent_documents == []


async def test_revoke_by_username(owner_ctx, storage):
    code = await _mint(owner_ctx)
    u = FakeUpdate(
        effective_message=FakeMessage(),
        effective_user=FakeUser(id=99, username="nigora", language_code="en"),
        effective_chat=FakeChat(id=99),
    )
    await handlers.join(u, owner_ctx, code_text=code)

    owner_ctx.args = ["@nigora"]
    await handlers.revoke(_chat_update(OWNER, OWNER), owner_ctx)
    assert storage.recruiter_chat_ids() == []


async def test_roster_lists_who_joined(owner_ctx, storage):
    code = await _mint(owner_ctx)
    u = FakeUpdate(
        effective_message=FakeMessage(),
        effective_user=FakeUser(id=99, full_name="Nigora Y", username="nigora",
                                language_code="en"),
        effective_chat=FakeChat(id=99),
    )
    await handlers.join(u, owner_ctx, code_text=code)

    r = _chat_update(OWNER, OWNER)
    await handlers.recruiters(r, owner_ctx)
    out = _last(r)
    assert "Nigora Y" in out and "@nigora" in out and "99" in out


async def test_roster_and_invites_are_owner_only(context, storage):
    u = _chat_update(12345, 12345)
    await handlers.recruiters(u, context)
    assert "Only the bot owner" in _last(u)

    u2 = _chat_update(12345, 12345)
    await handlers.open_invites(u2, context)
    assert "Only the bot owner" in _last(u2)


async def test_claim_disabled_without_secret(settings, storage, bot):
    ctx = FakeContext(replace(settings, admin_secret="", owner_ids=[]), storage, bot)
    u = _chat_update(5, 5, text="/claim")
    await handlers.claim(u, ctx)
    assert "ADMIN_SECRET" in _last(u)
    assert storage.owner_count() == 0


async def test_claim_rejects_a_wrong_secret(settings, storage, bot):
    ctx = FakeContext(replace(settings, owner_ids=[]), storage, bot)
    u = _chat_update(5, 5, text="/claim nope")
    ctx.args = ["nope"]
    await handlers.claim(u, ctx)
    assert "Wrong secret" in _last(u)
    assert storage.owner_count() == 0


async def test_env_owner_needs_no_claim(settings, storage, bot):
    ctx = FakeContext(replace(settings, owner_ids=[OWNER]), storage, bot)
    assert handlers._is_owner(ctx, OWNER) is True
    assert handlers._is_owner(ctx, 999) is False
