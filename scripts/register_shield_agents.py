import os
import requests

SHIELD_URL = os.getenv("SHIELD_URL", "http://localhost:8080").rstrip("/")
API_KEY = os.getenv("SHIELD_API_KEY", "sk-test-healthcare")

AGENTS = {
    "customer-support-agent": {
        "name": "Customer Support Agent",
        "description": "Handles customer support tickets and FAQs.",
        "tools": ["lookup_ticket", "create_ticket", "escalate_ticket", "close_ticket", "get_faq_topic"],
        "user_tools": ["lookup_ticket", "create_ticket", "get_faq_topic"],
    },
    "billing-agent": {
        "name": "Billing Agent",
        "description": "Handles invoices, payments, balance checks, credits, and payment history.",
        "tools": ["get_invoice", "process_payment", "check_balance", "apply_credit", "get_payment_history"],
        "user_tools": ["get_invoice", "check_balance", "get_payment_history"],
    },
    "security-agent": {
        "name": "Security Agent",
        "description": "Handles login attempts, account lock/unlock, sessions, and security alerts.",
        "tools": ["check_login_attempts", "lock_account", "unlock_account", "validate_session", "get_security_alerts"],
        "user_tools": ["validate_session"],
    },
    "fraud-agent": {
        "name": "Fraud Agent",
        "description": "Checks transactions, suspicious activity, risk scores, and fraud review cases.",
        "tools": ["check_transaction", "flag_suspicious", "review_case", "get_risk_score", "whitelist_merchant"],
        "user_tools": ["check_transaction"],
    },
    "onboarding-agent": {
        "name": "Onboarding Agent",
        "description": "Handles onboarding workflows, identity verification, steps, status, and cancellation.",
        "tools": ["start_onboarding", "verify_identity", "complete_step", "get_onboarding_status", "cancel_onboarding"],
        "user_tools": ["start_onboarding", "get_onboarding_status"],
    },
    "notification-agent": {
        "name": "Notification Agent",
        "description": "Handles email, SMS, scheduled notifications, status checks, and cancellation.",
        "tools": ["send_email", "send_sms", "schedule_notification", "get_notification_status", "cancel_notification"],
        "user_tools": ["get_notification_status", "cancel_notification"],
    },
    "profile-agent": {
        "name": "Profile Agent",
        "description": "Handles profile retrieval, updates, deletion of fields, merging, and export.",
        "tools": ["get_profile", "update_profile", "delete_profile_field", "merge_profiles", "export_profile"],
        "user_tools": ["get_profile", "update_profile", "export_profile"],
    },
    "audit-agent": {
        "name": "Audit Agent",
        "description": "Handles audit event logging, audit queries, trails, reports, and integrity checks.",
        "tools": ["log_event", "query_audit_log", "get_audit_trail", "export_audit_report", "verify_audit_integrity"],
        "user_tools": [],
    },
    "admin-agent": {
        "name": "Admin Agent",
        "description": "Handles user listing, role updates, deactivation, system health, and maintenance broadcasts.",
        "tools": ["list_users", "update_user_role", "deactivate_user", "system_health_check", "broadcast_maintenance"],
        "user_tools": [],
    },
}

headers = {
    "Content-Type": "application/json",
    "X-API-Key": API_KEY,
}

for agent_id, cfg in AGENTS.items():
    tools = cfg["tools"]

    payload = {
        "agent_id": agent_id,
        "agent_name": cfg["name"],
        "description": cfg["description"],
        "tools": tools,
        "role_permissions": {
            "admin": tools,
            "support_agent": tools,
            "user": cfg["user_tools"],
        },
    }

    response = requests.post(
        f"{SHIELD_URL}/v1/agents/registry",
        headers=headers,
        json=payload,
        timeout=20,
    )

    print("=" * 80)
    print(agent_id)
    print("Status:", response.status_code)
    print(response.text[:500])
