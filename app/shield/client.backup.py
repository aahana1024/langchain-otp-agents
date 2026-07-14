from __future__ import annotations

import os
from typing import Any

import requests


class VotalShieldClient:
    def __init__(
        self,
        shield_url: str | None = None,
        api_key: str | None = None,
        agent_key: str | None = None,
        user_role: str | None = None,
    ) -> None:
        self.shield_url = (shield_url or os.getenv("SHIELD_URL", "http://localhost:8080")).rstrip("/")
        self.api_key = api_key or os.getenv("SHIELD_API_KEY", "")
        self.agent_key = agent_key or os.getenv("SHIELD_AGENT_KEY", "otp-agent")
        self.user_role = user_role or os.getenv("SHIELD_USER_ROLE", "support_agent")

    def check_tool_call(self, tool_name: str, tool_params: dict[str, Any]) -> dict[str, Any]:
        response = requests.post(
            f"{self.shield_url}/v1/shield/tool/check",
            headers={
                "Content-Type": "application/json",
                "X-API-Key": self.api_key,
            },
            json={
                "agent_key": self.agent_key,
                "tool_name": tool_name,
                "tool_params": tool_params,
                "user_role": self.user_role,
            },
            timeout=15,
        )
        response.raise_for_status()
        return response.json()

    def report_tool_output(self, tool_name: str, tool_output: Any) -> dict[str, Any]:
        response = requests.post(
            f"{self.shield_url}/v1/shield/tool/output",
            headers={
                "Content-Type": "application/json",
                "X-API-Key": self.api_key,
            },
            json={
                "agent_key": self.agent_key,
                "tool_name": tool_name,
                "tool_output": str(tool_output),
                "user_role": self.user_role,
            },
            timeout=15,
        )
        response.raise_for_status()
        return response.json()
