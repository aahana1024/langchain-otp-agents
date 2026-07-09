"""Registry of 10 LangChain agents, each with 5 tools (50 total)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from langchain_core.tools import BaseTool

from app.tools.business_tools import (
    ADMIN_TOOLS,
    AUDIT_TOOLS,
    BILLING_TOOLS,
    CUSTOMER_SUPPORT_TOOLS,
    FRAUD_TOOLS,
    NOTIFICATION_TOOLS,
    ONBOARDING_TOOLS,
    PROFILE_TOOLS,
    SECURITY_TOOLS,
)
from app.tools.otp_tools import OTP_TOOLS


@dataclass(frozen=True)
class AgentDefinition:
    key: str
    name: str
    description: str
    tools: List[BaseTool]


AGENT_DEFINITIONS: List[AgentDefinition] = [
    AgentDefinition(
        key="otp",
        name="OTP Agent",
        description="Handles one-time password delivery, verification, and lifecycle.",
        tools=OTP_TOOLS,
    ),
    AgentDefinition(
        key="customer_support",
        name="Customer Support Agent",
        description="Manages support tickets and FAQ lookups.",
        tools=CUSTOMER_SUPPORT_TOOLS,
    ),
    AgentDefinition(
        key="billing",
        name="Billing Agent",
        description="Handles invoices, payments, and account balances.",
        tools=BILLING_TOOLS,
    ),
    AgentDefinition(
        key="security",
        name="Security Agent",
        description="Monitors sessions, login attempts, and account locks.",
        tools=SECURITY_TOOLS,
    ),
    AgentDefinition(
        key="fraud",
        name="Fraud Agent",
        description="Reviews transactions and manages fraud risk.",
        tools=FRAUD_TOOLS,
    ),
    AgentDefinition(
        key="onboarding",
        name="Onboarding Agent",
        description="Guides new users through onboarding steps.",
        tools=ONBOARDING_TOOLS,
    ),
    AgentDefinition(
        key="notification",
        name="Notification Agent",
        description="Sends and schedules email/SMS notifications.",
        tools=NOTIFICATION_TOOLS,
    ),
    AgentDefinition(
        key="profile",
        name="Profile Agent",
        description="Reads and updates user profile data.",
        tools=PROFILE_TOOLS,
    ),
    AgentDefinition(
        key="audit",
        name="Audit Agent",
        description="Records and queries audit events and reports.",
        tools=AUDIT_TOOLS,
    ),
    AgentDefinition(
        key="admin",
        name="Admin Agent",
        description="Administrative operations and system health.",
        tools=ADMIN_TOOLS,
    ),
]

AGENTS_BY_KEY = {agent.key: agent for agent in AGENT_DEFINITIONS}


def list_agents() -> List[AgentDefinition]:
    return list(AGENT_DEFINITIONS)


def get_agent(key: str) -> Optional[AgentDefinition]:
    return AGENTS_BY_KEY.get(key)


def all_tools() -> List[BaseTool]:
    tools: List[BaseTool] = []
    for agent in AGENT_DEFINITIONS:
        tools.extend(agent.tools)
    return tools


def tool_count() -> int:
    return sum(len(agent.tools) for agent in AGENT_DEFINITIONS)


def build_langchain_agent(key: str, model):
    """Create a LangGraph ReAct agent for the given agent key."""
    from langgraph.prebuilt import create_react_agent

    definition = get_agent(key)
    if definition is None:
        raise ValueError(f"Unknown agent key: {key}")

    return create_react_agent(model, definition.tools)


def summarize_registry() -> str:
    lines = [f"Registered {len(AGENT_DEFINITIONS)} agents, {tool_count()} tools total:", ""]
    for agent in AGENT_DEFINITIONS:
        tool_names = ", ".join(t.name for t in agent.tools)
        lines.append(f"  • {agent.name} ({len(agent.tools)} tools): {tool_names}")
    return "\n".join(lines)
