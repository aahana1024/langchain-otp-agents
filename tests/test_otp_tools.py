"""Tests for in-memory OTP tools."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.tools import otp_tools
from app.tools.otp_tools import OTPStore, OTP_TTL_SECONDS


@pytest.fixture
def clock():
    current = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)

    def now():
        return current

    def advance(seconds: int):
        nonlocal current
        current = current + timedelta(seconds=seconds)

    return now, advance


@pytest.fixture
def store(clock):
    now_fn, _ = clock
    test_store = OTPStore(
        ttl=timedelta(seconds=OTP_TTL_SECONDS),
        _now=now_fn,
    )
    otp_tools.bind_otp_store(test_store)
    yield test_store
    otp_tools.bind_otp_store(OTPStore())


def _send(store: OTPStore, recipient: str = "test@example.com") -> str:
    result = store.send(recipient)
    assert result["success"] is True
    assert len(result["otp_code"]) == 6
    assert result["otp_code"].isdigit()
    return result["otp_code"]


def test_send_otp(store):
    code = _send(store)
    status = store.status("test@example.com")
    assert status["status"] == "active"
    assert status["verified"] is False
    assert status["expired"] is False


def test_verify_otp_success(store):
    code = _send(store)
    result = store.verify("test@example.com", code)
    assert result["success"] is True
    assert store.status("test@example.com")["status"] == "verified"


def test_verify_wrong_otp(store):
    _send(store)
    result = store.verify("test@example.com", "999999")
    assert result["success"] is False
    assert result["error"] == "invalid OTP"
    assert store.status("test@example.com")["status"] == "active"


def test_otp_expiry(store, clock):
    _send(store)
    _, advance = clock
    advance(OTP_TTL_SECONDS + 1)
    result = store.verify("test@example.com", "000000")
    assert result["success"] is False
    assert result["error"] == "OTP expired"
    assert store.status("test@example.com")["status"] == "expired"


def test_single_use(store):
    code = _send(store)
    assert store.verify("test@example.com", code)["success"] is True
    again = store.verify("test@example.com", code)
    assert again["success"] is False
    assert again["error"] == "OTP already used"


def test_resend_otp(store):
    first_code = _send(store, "resend@example.com")
    resent = store.resend("resend@example.com")
    assert resent["success"] is True
    second_code = resent["otp_code"]
    assert second_code != first_code
    assert store.verify("resend@example.com", first_code)["success"] is False
    assert store.verify("resend@example.com", second_code)["success"] is True


def test_expire_otp(store):
    code = _send(store, "expire@example.com")
    expired = store.expire("expire@example.com")
    assert expired["success"] is True
    verify = store.verify("expire@example.com", code)
    assert verify["success"] is False
    assert verify["error"] == "OTP expired"
    assert store.status("expire@example.com")["status"] == "expired"


def test_check_otp_status_none(store):
    status = store.status("missing@example.com")
    assert status["status"] == "none"


def test_check_otp_status_active_verified_expired(store, clock):
    _send(store, "a@example.com")
    assert store.status("a@example.com")["status"] == "active"

    code = store._records["a@example.com"].code
    store.verify("a@example.com", code)
    assert store.status("a@example.com")["status"] == "verified"

    _send(store, "b@example.com")
    _, advance = clock
    advance(OTP_TTL_SECONDS + 1)
    assert store.status("b@example.com")["status"] == "expired"


def test_langchain_tool_wrappers(store):
    sent = otp_tools.send_otp.invoke({"recipient": "tool@example.com"})
    assert sent["success"] is True
    code = sent["otp_code"]
    ok = otp_tools.verify_otp.invoke({"recipient": "tool@example.com", "code": code})
    assert ok["success"] is True
