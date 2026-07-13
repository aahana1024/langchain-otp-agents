"""FastAPI web API for LangChain OTP Agents."""

from __future__ import annotations

from typing import List

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.agents.agent_registry import AGENT_DEFINITIONS, tool_count
from app.tools.otp_tools import otp_store

app = FastAPI(title="LangChain OTP Agents API")


class OTPSendRequest(BaseModel):
    phone_number: str = Field(..., min_length=1)
    purpose: str = Field(..., min_length=1)


class OTPVerifyRequest(BaseModel):
    phone_number: str = Field(..., min_length=1)
    otp_code: str = Field(..., min_length=1)


@app.get("/", response_class=HTMLResponse)
def homepage() -> str:
    agent_total = len(AGENT_DEFINITIONS)
    tool_total = tool_count()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LangChain OTP Agents Demo</title>
  <style>
    body {{
      font-family: system-ui, -apple-system, sans-serif;
      line-height: 1.6;
      max-width: 42rem;
      margin: 2rem auto;
      padding: 0 1.25rem;
      color: #1a1a1a;
      background: #f8f9fa;
    }}
    h1 {{ margin-bottom: 0.25rem; }}
    .status {{
      display: inline-block;
      padding: 0.25rem 0.75rem;
      border-radius: 999px;
      background: #d1fae5;
      color: #065f46;
      font-weight: 600;
      font-size: 0.9rem;
    }}
    .stats {{
      margin: 1.5rem 0;
      padding: 1rem 1.25rem;
      background: #fff;
      border: 1px solid #e5e7eb;
      border-radius: 8px;
    }}
    ul {{ padding-left: 1.25rem; }}
    a {{ color: #2563eb; }}
    .note {{
      margin-top: 2rem;
      padding: 1rem 1.25rem;
      background: #fffbeb;
      border: 1px solid #fde68a;
      border-radius: 8px;
      font-size: 0.95rem;
    }}
  </style>
</head>
<body>
  <h1>LangChain OTP Agents Demo</h1>
  <p><span class="status">API online</span></p>

  <div class="stats">
    <p><strong>{agent_total} agents</strong> &middot; <strong>{tool_total} tools</strong></p>
    <p>In-memory OTP with 10 LangChain agents, each wired to 5 tools.</p>
  </div>

  <h2>API endpoints</h2>
  <ul>
    <li><a href="/health">/health</a> &mdash; service health check</li>
    <li><a href="/summary">/summary</a> &mdash; agent and tool counts</li>
    <li><a href="/agents">/agents</a> &mdash; full agent registry</li>
    <li><a href="/docs">/docs</a> &mdash; interactive API docs</li>
  </ul>

  <p class="note">
    <strong>Phase 1 (standalone):</strong> Votal Shield is not integrated yet.
    OTP logic runs in-memory inside this service with no external backend.
  </p>
</body>
</html>"""


@app.get("/health")
def health() -> dict:
    return {"status": "healthy"}


@app.get("/summary")
def summary() -> dict:
    return {
        "total_agents": len(AGENT_DEFINITIONS),
        "total_tools": tool_count(),
    }


@app.post("/otp/send")
def otp_send(body: OTPSendRequest) -> dict:
    result = otp_store.send(body.phone_number)
    if result.get("success"):
        result["purpose"] = body.purpose
    return result


@app.post("/otp/verify")
def otp_verify(body: OTPVerifyRequest) -> dict:
    return otp_store.verify(body.phone_number, body.otp_code)


@app.get("/agents")
def agents() -> List[dict]:
    return [
        {
            "key": agent.key,
            "name": agent.name,
            "description": agent.description,
            "tools": [tool.name for tool in agent.tools],
        }
        for agent in AGENT_DEFINITIONS
    ]
