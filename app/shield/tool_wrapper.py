import os

from app.shield.client import VotalShieldClient


def shield_enabled():
    return os.getenv("SHIELD_ENABLED", "false").lower() == "true"


def run_tool_with_shield(tool, tool_args):
    if not shield_enabled():
        return tool.invoke(tool_args)

    client = VotalShieldClient()
    tool_name = getattr(tool, "name", str(tool))

    check = client.check_tool_call(tool_name, tool_args)

    if check.get("allowed") is False or check.get("action") == "block":
        reason = check.get("message") or check.get("reason") or "Blocked by policy"
        return f"BLOCKED by Votal Shield: {reason}"

    result = tool.invoke(tool_args)

    try:
        client.report_tool_output(tool_name, result)
    except Exception as exc:
        print(f"[Shield warning] output report failed: {exc}")

    return result
