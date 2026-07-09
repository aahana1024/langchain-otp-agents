"""Standalone LangChain OTP + business agents application."""

from __future__ import annotations

import argparse
import json
import os
import sys

from dotenv import load_dotenv

from app.agents.agent_registry import (
    AGENT_DEFINITIONS,
    build_langchain_agent,
    summarize_registry,
    tool_count,
)
from app.tools.otp_tools import (
    check_otp_status,
    expire_otp,
    resend_otp,
    send_otp,
    verify_otp,
)


def _print_json(data: dict) -> None:
    print(json.dumps(data, indent=2))


def run_demo() -> None:
    """Direct tool demo — no LLM required."""
    print("=" * 60)
    print("LangChain OTP Agents — DEMO MODE (no OPENAI_API_KEY)")
    print("=" * 60)
    print()
    print(summarize_registry())
    print()
    print(f"Total: {len(AGENT_DEFINITIONS)} agents, {tool_count()} tools")
    print()
    print("-" * 60)
    print("OTP workflow demo (in-memory, real logic)")
    print("-" * 60)

    recipient = "user@example.com"

    print("\n1) send_otp")
    sent = send_otp.invoke({"recipient": recipient})
    _print_json(sent)
    code = sent["otp_code"]

    print("\n2) check_otp_status (active)")
    _print_json(check_otp_status.invoke({"recipient": recipient}))

    print("\n3) verify_otp (wrong code)")
    _print_json(verify_otp.invoke({"recipient": recipient, "code": "000000"}))

    print("\n4) verify_otp (correct code)")
    _print_json(verify_otp.invoke({"recipient": recipient, "code": code}))

    print("\n5) verify_otp again (single-use — should fail)")
    _print_json(verify_otp.invoke({"recipient": recipient, "code": code}))

    print("\n6) resend_otp (new session)")
    resent = send_otp.invoke({"recipient": "phone:+15551234567"})
    _print_json(resent)
    new_code = resent["otp_code"]

    print("\n7) expire_otp")
    _print_json(expire_otp.invoke({"recipient": "phone:+15551234567"}))

    print("\n8) verify after manual expire (should fail)")
    _print_json(verify_otp.invoke({"recipient": "phone:+15551234567", "code": new_code}))

    print("\n9) resend_otp on fresh session")
    fresh = send_otp.invoke({"recipient": "resend@example.com"})
    _print_json(resend_otp.invoke({"recipient": "resend@example.com"}))

    print("\n10) check_otp_status (final)")
    _print_json(check_otp_status.invoke({"recipient": "resend@example.com"}))

    print()
    print("Demo complete. Set OPENAI_API_KEY to run agent mode.")


def run_agent_mode(agent_key: str, prompt: str) -> None:
    """Run a LangChain ReAct agent (requires OPENAI_API_KEY)."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("ERROR: OPENAI_API_KEY is not set. Running in demo mode instead.", file=sys.stderr)
        run_demo()
        return

    from langchain_openai import ChatOpenAI

    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    model = ChatOpenAI(model=model_name, temperature=0)
    agent = build_langchain_agent(agent_key, model)

    print(f"Running {agent_key} agent with model {model_name}")
    print(f"Prompt: {prompt}\n")

    result = agent.invoke({"messages": [("user", prompt)]})
    messages = result.get("messages", [])
    if messages:
        last = messages[-1]
        content = getattr(last, "content", str(last))
        print(content)
    else:
        print(json.dumps(result, indent=2, default=str))


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="LangChain OTP Agents — standalone demo or LLM agent mode"
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "demo", "agent"],
        default="auto",
        help="auto: demo without API key, agent with API key (default: auto)",
    )
    parser.add_argument(
        "--agent",
        default="otp",
        choices=[a.key for a in AGENT_DEFINITIONS],
        help="Agent to run in agent mode (default: otp)",
    )
    parser.add_argument(
        "--prompt",
        default="Send an OTP to user@example.com, then verify it.",
        help="User prompt for agent mode",
    )
    args = parser.parse_args()

    has_key = bool(os.getenv("OPENAI_API_KEY"))

    if args.mode == "demo" or (args.mode == "auto" and not has_key):
        run_demo()
    elif args.mode == "agent" or (args.mode == "auto" and has_key):
        run_agent_mode(args.agent, args.prompt)
    else:
        run_demo()


if __name__ == "__main__":
    main()
