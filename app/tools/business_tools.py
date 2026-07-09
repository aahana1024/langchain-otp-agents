"""Deterministic simulated business tools for non-OTP agents."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from langchain_core.tools import tool


def _digest(*parts: Any) -> str:
    payload = "|".join(str(p) for p in parts)
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


def _sim(resource: str, **fields: Any) -> dict:
    base = {
        "success": True,
        "resource": resource,
        "simulated": True,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    base.update(fields)
    return base


# --- Customer Support (5) ---


@tool
def lookup_ticket(ticket_id: str) -> dict:
    """Look up a support ticket by ID."""
    return _sim(
        "ticket",
        ticket_id=ticket_id,
        status="open" if int(_digest(ticket_id)[0], 16) % 2 == 0 else "pending",
        subject=f"Support request {ticket_id[:6]}",
    )


@tool
def create_ticket(subject: str, description: str) -> dict:
    """Create a new customer support ticket."""
    ticket_id = f"TCK-{_digest(subject, description)}"
    return _sim("ticket", ticket_id=ticket_id, subject=subject, status="open")


@tool
def escalate_ticket(ticket_id: str) -> dict:
    """Escalate a ticket to tier-2 support."""
    return _sim("ticket", ticket_id=ticket_id, status="escalated", priority="high")


@tool
def close_ticket(ticket_id: str) -> dict:
    """Close a resolved support ticket."""
    return _sim("ticket", ticket_id=ticket_id, status="closed")


@tool
def get_faq_topic(topic: str) -> dict:
    """Return FAQ content for a topic."""
    return _sim(
        "faq",
        topic=topic,
        answer=f"Deterministic FAQ answer for '{topic}' (ref {_digest(topic)})",
    )


CUSTOMER_SUPPORT_TOOLS = [
    lookup_ticket,
    create_ticket,
    escalate_ticket,
    close_ticket,
    get_faq_topic,
]


# --- Billing (5) ---


@tool
def get_invoice(invoice_id: str) -> dict:
    """Fetch invoice details by invoice ID."""
    amount_cents = (int(_digest(invoice_id), 16) % 50000) + 1000
    return _sim("invoice", invoice_id=invoice_id, amount_cents=amount_cents, currency="USD")


@tool
def process_payment(account_id: str, amount: float) -> dict:
    """Process a payment for an account."""
    payment_id = f"PAY-{_digest(account_id, amount)}"
    return _sim(
        "payment",
        payment_id=payment_id,
        account_id=account_id,
        amount=round(amount, 2),
        status="completed",
    )


@tool
def check_balance(account_id: str) -> dict:
    """Return the current account balance."""
    balance = (int(_digest(account_id), 16) % 100000) / 100
    return _sim("balance", account_id=account_id, balance=round(balance, 2), currency="USD")


@tool
def apply_credit(account_id: str, amount: float) -> dict:
    """Apply account credit."""
    return _sim(
        "credit",
        account_id=account_id,
        amount=round(amount, 2),
        new_balance=round(amount + (int(_digest(account_id), 16) % 1000) / 10, 2),
    )


@tool
def get_payment_history(account_id: str) -> dict:
    """List recent payments for an account."""
    return _sim(
        "payment_history",
        account_id=account_id,
        payments=[
            {"id": f"PAY-{_digest(account_id, 1)}", "amount": 19.99},
            {"id": f"PAY-{_digest(account_id, 2)}", "amount": 49.0},
        ],
    )


BILLING_TOOLS = [
    get_invoice,
    process_payment,
    check_balance,
    apply_credit,
    get_payment_history,
]


# --- Security (5) ---


@tool
def check_login_attempts(user_id: str) -> dict:
    """Return recent failed login attempts for a user."""
    attempts = int(_digest(user_id)[0], 16) % 6
    return _sim("login_attempts", user_id=user_id, failed_attempts=attempts)


@tool
def lock_account(user_id: str) -> dict:
    """Lock a user account."""
    return _sim("account_lock", user_id=user_id, locked=True)


@tool
def unlock_account(user_id: str) -> dict:
    """Unlock a user account."""
    return _sim("account_lock", user_id=user_id, locked=False)


@tool
def validate_session(session_id: str) -> dict:
    """Validate an active user session."""
    valid = int(_digest(session_id)[1], 16) % 10 != 0
    return _sim("session", session_id=session_id, valid=valid)


@tool
def get_security_alerts(user_id: str) -> dict:
    """Fetch security alerts for a user."""
    return _sim(
        "security_alerts",
        user_id=user_id,
        alerts=[{"id": f"ALR-{_digest(user_id)}", "severity": "medium"}],
    )


SECURITY_TOOLS = [
    check_login_attempts,
    lock_account,
    unlock_account,
    validate_session,
    get_security_alerts,
]


# --- Fraud (5) ---


@tool
def check_transaction(transaction_id: str) -> dict:
    """Review a transaction for fraud signals."""
    risk = int(_digest(transaction_id)[2], 16) % 100
    return _sim(
        "transaction_review",
        transaction_id=transaction_id,
        risk_score=risk,
        flagged=risk > 70,
    )


@tool
def flag_suspicious(user_id: str, reason: str) -> dict:
    """Flag a user as suspicious."""
    return _sim("fraud_flag", user_id=user_id, reason=reason, flagged=True)


@tool
def review_case(case_id: str) -> dict:
    """Open a fraud review case."""
    return _sim("fraud_case", case_id=case_id, status="under_review")


@tool
def get_risk_score(user_id: str) -> dict:
    """Compute a deterministic fraud risk score."""
    score = int(_digest(user_id), 16) % 100
    return _sim("risk_score", user_id=user_id, score=score, level="low" if score < 40 else "high")


@tool
def whitelist_merchant(merchant_id: str) -> dict:
    """Add a merchant to the fraud whitelist."""
    return _sim("merchant_whitelist", merchant_id=merchant_id, whitelisted=True)


FRAUD_TOOLS = [
    check_transaction,
    flag_suspicious,
    review_case,
    get_risk_score,
    whitelist_merchant,
]


# --- Onboarding (5) ---


@tool
def start_onboarding(user_id: str) -> dict:
    """Start onboarding for a new user."""
    return _sim("onboarding", user_id=user_id, status="started", step="welcome")


@tool
def verify_identity(user_id: str, document_type: str) -> dict:
    """Verify user identity with a document type."""
    passed = int(_digest(user_id, document_type)[3], 16) % 5 != 0
    return _sim(
        "identity_verification",
        user_id=user_id,
        document_type=document_type,
        verified=passed,
    )


@tool
def complete_step(user_id: str, step_name: str) -> dict:
    """Mark an onboarding step complete."""
    return _sim("onboarding_step", user_id=user_id, step=step_name, completed=True)


@tool
def get_onboarding_status(user_id: str) -> dict:
    """Get current onboarding progress."""
    progress = int(_digest(user_id)[4], 16) % 101
    return _sim("onboarding_status", user_id=user_id, progress_percent=progress)


@tool
def cancel_onboarding(user_id: str) -> dict:
    """Cancel an in-progress onboarding flow."""
    return _sim("onboarding", user_id=user_id, status="cancelled")


ONBOARDING_TOOLS = [
    start_onboarding,
    verify_identity,
    complete_step,
    get_onboarding_status,
    cancel_onboarding,
]


# --- Notification (5) ---


@tool
def send_email(recipient: str, subject: str, body: str) -> dict:
    """Send a simulated email notification."""
    notification_id = f"EML-{_digest(recipient, subject)}"
    return _sim("email", notification_id=notification_id, recipient=recipient, subject=subject)


@tool
def send_sms(phone: str, message: str) -> dict:
    """Send a simulated SMS notification."""
    notification_id = f"SMS-{_digest(phone, message)}"
    return _sim("sms", notification_id=notification_id, phone=phone, message_preview=message[:40])


@tool
def schedule_notification(user_id: str, channel: str, message: str, schedule_time: str) -> dict:
    """Schedule a future notification."""
    notification_id = f"SCH-{_digest(user_id, channel, schedule_time)}"
    return _sim(
        "scheduled_notification",
        notification_id=notification_id,
        user_id=user_id,
        channel=channel,
        schedule_time=schedule_time,
    )


@tool
def get_notification_status(notification_id: str) -> dict:
    """Check delivery status of a notification."""
    statuses = ["queued", "sent", "delivered"]
    status = statuses[int(_digest(notification_id)[5], 16) % len(statuses)]
    return _sim("notification_status", notification_id=notification_id, status=status)


@tool
def cancel_notification(notification_id: str) -> dict:
    """Cancel a queued notification."""
    return _sim("notification_status", notification_id=notification_id, status="cancelled")


NOTIFICATION_TOOLS = [
    send_email,
    send_sms,
    schedule_notification,
    get_notification_status,
    cancel_notification,
]


# --- Profile (5) ---


@tool
def get_profile(user_id: str) -> dict:
    """Fetch a user profile."""
    return _sim(
        "profile",
        user_id=user_id,
        display_name=f"User {_digest(user_id)[:6]}",
        email=f"{user_id}@example.com",
    )


@tool
def update_profile(user_id: str, field: str, value: str) -> dict:
    """Update a single profile field."""
    return _sim("profile_update", user_id=user_id, field=field, value=value)


@tool
def delete_profile_field(user_id: str, field: str) -> dict:
    """Delete a field from a user profile."""
    return _sim("profile_update", user_id=user_id, field=field, deleted=True)


@tool
def merge_profiles(primary_id: str, secondary_id: str) -> dict:
    """Merge two user profiles."""
    return _sim(
        "profile_merge",
        primary_id=primary_id,
        secondary_id=secondary_id,
        merged_profile_id=primary_id,
    )


@tool
def export_profile(user_id: str) -> dict:
    """Export profile data as JSON."""
    data = {"user_id": user_id, "export_ref": _digest(user_id, "export")}
    return _sim("profile_export", user_id=user_id, payload=json.dumps(data))


PROFILE_TOOLS = [
    get_profile,
    update_profile,
    delete_profile_field,
    merge_profiles,
    export_profile,
]


# --- Audit (5) ---


@tool
def log_event(actor: str, action: str, resource: str) -> dict:
    """Write an audit log event."""
    event_id = f"AUD-{_digest(actor, action, resource)}"
    return _sim("audit_event", event_id=event_id, actor=actor, action=action, resource=resource)


@tool
def query_audit_log(filter_text: str) -> dict:
    """Query audit log entries by filter text."""
    return _sim(
        "audit_query",
        filter=filter_text,
        results=[{"id": f"AUD-{_digest(filter_text, i)}"} for i in range(3)],
    )


@tool
def get_audit_trail(resource_id: str) -> dict:
    """Get audit trail for a resource."""
    return _sim(
        "audit_trail",
        resource_id=resource_id,
        events=[{"action": "read"}, {"action": "update"}],
    )


@tool
def export_audit_report(start_date: str, end_date: str) -> dict:
    """Export an audit report for a date range."""
    report_id = f"RPT-{_digest(start_date, end_date)}"
    return _sim("audit_report", report_id=report_id, start_date=start_date, end_date=end_date)


@tool
def verify_audit_integrity(report_id: str) -> dict:
    """Verify integrity hash of an audit report."""
    valid = int(_digest(report_id)[6], 16) % 10 != 9
    return _sim("audit_integrity", report_id=report_id, valid=valid)


AUDIT_TOOLS = [
    log_event,
    query_audit_log,
    get_audit_trail,
    export_audit_report,
    verify_audit_integrity,
]


# --- Admin (5) ---


@tool
def list_users(page: int = 1, limit: int = 10) -> dict:
    """List users with pagination."""
    return _sim(
        "user_list",
        page=page,
        limit=limit,
        users=[{"id": f"USR-{_digest(page, i)}"} for i in range(min(limit, 3))],
    )


@tool
def update_user_role(user_id: str, role: str) -> dict:
    """Update a user's role."""
    return _sim("user_role", user_id=user_id, role=role)


@tool
def deactivate_user(user_id: str) -> dict:
    """Deactivate a user account."""
    return _sim("user", user_id=user_id, active=False)


@tool
def system_health_check() -> dict:
    """Run a simulated system health check."""
    return _sim("health", status="healthy", services=["api", "db", "queue"])


@tool
def broadcast_maintenance(message: str, start_time: str) -> dict:
    """Broadcast a maintenance window notice."""
    notice_id = f"MNT-{_digest(message, start_time)}"
    return _sim("maintenance", notice_id=notice_id, message=message, start_time=start_time)


ADMIN_TOOLS = [
    list_users,
    update_user_role,
    deactivate_user,
    system_health_check,
    broadcast_maintenance,
]
