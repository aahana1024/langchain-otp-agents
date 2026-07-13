# LangChain OTP Agents

A **standalone** LangChain application with **10 agents** and **50 tools** (5 per agent). OTP logic is real and in-memory; all other tools are deterministic simulations.

No external services are required — this app does **not** connect to Votal Shield or any other backend.

## Agents & Tools

| Agent | Tools |
|-------|-------|
| **OTP Agent** | `send_otp`, `verify_otp`, `resend_otp`, `expire_otp`, `check_otp_status` |
| **Customer Support Agent** | `lookup_ticket`, `create_ticket`, `escalate_ticket`, `close_ticket`, `get_faq_topic` |
| **Billing Agent** | `get_invoice`, `process_payment`, `check_balance`, `apply_credit`, `get_payment_history` |
| **Security Agent** | `check_login_attempts`, `lock_account`, `unlock_account`, `validate_session`, `get_security_alerts` |
| **Fraud Agent** | `check_transaction`, `flag_suspicious`, `review_case`, `get_risk_score`, `whitelist_merchant` |
| **Onboarding Agent** | `start_onboarding`, `verify_identity`, `complete_step`, `get_onboarding_status`, `cancel_onboarding` |
| **Notification Agent** | `send_email`, `send_sms`, `schedule_notification`, `get_notification_status`, `cancel_notification` |
| **Profile Agent** | `get_profile`, `update_profile`, `delete_profile_field`, `merge_profiles`, `export_profile` |
| **Audit Agent** | `log_event`, `query_audit_log`, `get_audit_trail`, `export_audit_report`, `verify_audit_integrity` |
| **Admin Agent** | `list_users`, `update_user_role`, `deactivate_user`, `system_health_check`, `broadcast_maintenance` |

### OTP rules

- **6-digit** numeric code
- **5-minute** expiry
- **Single-use** — verified OTPs cannot be reused
- **In-memory** store (resets on process restart)

## Project structure

```
app/
  main.py                 # CLI entry point (demo + agent modes)
  api.py                  # FastAPI web API
  agents/
    agent_registry.py     # 10 agents, tool wiring, LangGraph factory
  tools/
    otp_tools.py          # Real in-memory OTP tools
    business_tools.py     # 45 simulated business tools
tests/
  test_otp_tools.py       # OTP unit tests
Procfile                  # Railway deployment
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # optional — only needed for agent mode
```

## Run

### Web API (local)

```bash
uvicorn app.api:app --reload
```

Endpoints: `GET /health`, `GET /summary`, `GET /agents`, `POST /otp/send`, `POST /otp/verify`.

### Demo mode (no API key)

Runs a full OTP workflow and prints the agent/tool registry:

```bash
python -m app.main
# or explicitly:
python -m app.main --mode demo
```

### Agent mode (requires `OPENAI_API_KEY`)

```bash
export OPENAI_API_KEY=sk-...
python -m app.main --mode agent --agent otp --prompt "Send OTP to user@example.com"
```

With `.env` configured, `auto` mode picks agent mode when the key is present:

```bash
python -m app.main --mode auto
```

## Tests

```bash
pytest tests/ -v
```

Covers: send, verify, wrong OTP, expiry, single-use, resend, manual expire, and status checks.

## Modes

| Mode | `OPENAI_API_KEY` | Behavior |
|------|------------------|----------|
| `demo` | not required | Direct tool invocation, OTP walkthrough |
| `agent` | required | LangGraph ReAct agent with OpenAI |
| `auto` | optional | Demo if unset, agent if set |
