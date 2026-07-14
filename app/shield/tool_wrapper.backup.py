from __future__ import annotations

import os
from typing import Any

from app.shield.client import VotalShieldClient


BLOCKED_PREFIX = "BLOCKED by Votal Shield"


def shield_enabled() -> bool:
    return os.getenv("SHIELD_ENABLED", "false").lower() == "true"


def run_tool_with_shield(tool, tool_args: dict[str, Any]):
    """
    Runs a LangChain tool with optional Votal Shield protection.

    If SHIELD_ENABLED=false, tool runs normally.
    If SHIELD_ENABLED=true, Shield checks before tool execution.
    """
    if not shield_enabled():
        return tool.invoke(tool_args)

    client = VotalShieldClient()
    tool_name = getattr(tool, "name", str(tool))

    check = client.check_tool_call(tool_name=tool_name, tool_params=tool_args)

    allowed = check.get("allowed", True) and check.get("action") != "block"

    if not allowed:
        reason = (
            check.get("message")
            or check.get("reason")
            or str(check.get("guardrail_results", "not permitted by policy"))
        )
        return f"{BLOCKED_PREFIX}: {reason}"

    result = tool.invoke(tool_args)

    try:
        client.report_tool_output(tool_name=tool_name, tool_output=result)
    except Exception as exc:
        print(f"[Shield warning] Tool output report failed: {exc}")

    return result
