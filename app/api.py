"""FastAPI web API for LangChain OTP Agents."""

from __future__ import annotations

from typing import List

from fastapi import FastAPI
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
