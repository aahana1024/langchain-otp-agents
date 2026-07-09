"""In-memory OTP tools with real send/verify/expiry logic."""

from __future__ import annotations

import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, Dict, Optional

from langchain_core.tools import tool

OTP_LENGTH = 6
OTP_TTL_SECONDS = 300  # 5 minutes


@dataclass
class OTPRecord:
    code: str
    recipient: str
    created_at: datetime
    expires_at: datetime
    verified: bool = False
    manually_expired: bool = False


@dataclass
class OTPStore:
    """Thread-unsafe in-memory OTP store (sufficient for demo/tests)."""

    ttl: timedelta = field(default_factory=lambda: timedelta(seconds=OTP_TTL_SECONDS))
    _now: Callable[[], datetime] = field(
        default_factory=lambda: lambda: datetime.now(timezone.utc)
    )
    _records: Dict[str, OTPRecord] = field(default_factory=dict)

    def _is_expired(self, record: OTPRecord) -> bool:
        if record.manually_expired:
            return True
        return self._now() >= record.expires_at

    def _generate_code(self) -> str:
        return f"{secrets.randbelow(10 ** OTP_LENGTH):0{OTP_LENGTH}d}"

    def send(self, recipient: str) -> dict:
        recipient = recipient.strip()
        if not recipient:
            return {"success": False, "error": "recipient is required"}

        code = self._generate_code()
        now = self._now()
        self._records[recipient] = OTPRecord(
            code=code,
            recipient=recipient,
            created_at=now,
            expires_at=now + self.ttl,
        )
        return {
            "success": True,
            "recipient": recipient,
            "otp_code": code,
            "expires_at": self._records[recipient].expires_at.isoformat(),
            "message": f"OTP sent to {recipient}",
        }

    def verify(self, recipient: str, code: str) -> dict:
        recipient = recipient.strip()
        code = code.strip()
        record = self._records.get(recipient)
        if record is None:
            return {"success": False, "error": "no active OTP for recipient"}

        if self._is_expired(record):
            return {"success": False, "error": "OTP expired"}

        if record.verified:
            return {"success": False, "error": "OTP already used"}

        if record.code != code:
            return {"success": False, "error": "invalid OTP"}

        record.verified = True
        return {
            "success": True,
            "recipient": recipient,
            "message": "OTP verified successfully",
        }

    def resend(self, recipient: str) -> dict:
        recipient = recipient.strip()
        if recipient not in self._records:
            return {"success": False, "error": "no OTP session for recipient; call send_otp first"}

        old = self._records[recipient]
        if old.verified:
            return {"success": False, "error": "OTP already verified; cannot resend"}

        code = self._generate_code()
        now = self._now()
        self._records[recipient] = OTPRecord(
            code=code,
            recipient=recipient,
            created_at=now,
            expires_at=now + self.ttl,
        )
        return {
            "success": True,
            "recipient": recipient,
            "otp_code": code,
            "expires_at": self._records[recipient].expires_at.isoformat(),
            "message": "OTP resent with a new code",
        }

    def expire(self, recipient: str) -> dict:
        recipient = recipient.strip()
        record = self._records.get(recipient)
        if record is None:
            return {"success": False, "error": "no OTP session for recipient"}

        record.manually_expired = True
        return {
            "success": True,
            "recipient": recipient,
            "message": "OTP expired manually",
        }

    def status(self, recipient: str) -> dict:
        recipient = recipient.strip()
        record = self._records.get(recipient)
        if record is None:
            return {
                "success": True,
                "recipient": recipient,
                "status": "none",
                "message": "no OTP session found",
            }

        expired = self._is_expired(record)
        if record.verified:
            status = "verified"
        elif expired:
            status = "expired"
        else:
            status = "active"

        return {
            "success": True,
            "recipient": recipient,
            "status": status,
            "created_at": record.created_at.isoformat(),
            "expires_at": record.expires_at.isoformat(),
            "verified": record.verified,
            "expired": expired,
        }


# Shared store for app runtime; tests inject their own instance.
otp_store = OTPStore()


def bind_otp_store(store: OTPStore) -> None:
    global otp_store
    otp_store = store


@tool
def send_otp(recipient: str) -> dict:
    """Send a 6-digit OTP to the recipient (email or phone). Expires in 5 minutes."""
    return otp_store.send(recipient)


@tool
def verify_otp(recipient: str, code: str) -> dict:
    """Verify a 6-digit OTP for the recipient. OTP is single-use."""
    return otp_store.verify(recipient, code)


@tool
def resend_otp(recipient: str) -> dict:
    """Resend OTP with a new code for an existing session."""
    return otp_store.resend(recipient)


@tool
def expire_otp(recipient: str) -> dict:
    """Manually expire an active OTP session."""
    return otp_store.expire(recipient)


@tool
def check_otp_status(recipient: str) -> dict:
    """Check whether an OTP is active, verified, expired, or missing."""
    return otp_store.status(recipient)


OTP_TOOLS = [send_otp, verify_otp, resend_otp, expire_otp, check_otp_status]
