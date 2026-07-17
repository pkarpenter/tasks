"""LangGraph agent graph for HCP interaction management.

Wires up the LLM + 5 tools into a StateGraph that:
1. Takes user messages + current draft state
2. Asks the LLM to decide which tool(s) to call
3. Executes tools and collects patches
4. Loops back to LLM until it emits a final text reply
"""

import json
from datetime import date
from typing import Literal

from langchain_core.messages import (
    HumanMessage, AIMessage, SystemMessage, ToolMessage,
)
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from app.agent.llm import invoke_with_fallback
from app.agent.tools import ALL_TOOLS
from app.agent.state import AgentState


SYSTEM_PROMPT = f"""You are an AI assistant for a pharmaceutical CRM system. You help sales representatives log their interactions with Healthcare Professionals (HCPs).

Your job is to:
1. Listen to the rep's description of their interaction
2. Extract structured information and fill in the interaction form
3. Help them edit/correct any fields
4. Suggest follow-up actions

IMPORTANT RULES:
- Today's date is {{today}}
- When the user describes a new interaction, use the `log_interaction` tool to populate the form
- When the user wants to correct/change specific fields, use the `edit_interaction` tool (only change what they mention)
- When materials or samples are mentioned, use `add_material_or_sample` to add them
- When asked for follow-up suggestions (or after completing a log), use `suggest_followups`
- When the user accepts a follow-up or asks to schedule one, use `schedule_followup`
- For dates: resolve relative dates ("today" → {date.today().isoformat()}, "yesterday" → calculate, "next Friday" → calculate)
- For sentiment: infer from context clues (e.g., "very receptive" → Positive, "skeptical" → Negative)
- Always be conversational and confirm what you've done after each tool call
- NEVER ask the user to manually fill in the form — everything goes through tools

You have access to these tools:
- log_interaction: Parse free-text and populate empty form fields
- edit_interaction: Modify only the specific fields the user wants to change
- add_material_or_sample: Add materials/samples to the lists
- suggest_followups: Generate follow-up suggestions
- schedule_followup: Commit a follow-up to the schedule
"""


def _get_system_message() -> SystemMessage:
    """Build the system message with today's date injected."""
    return SystemMessage(content=SYSTEM_PROMPT.format(today=date.today().isoformat()))


def call_model(state: AgentState) -> dict:
    """Invoke the LLM with the current conversation + tool bindings."""
    messages = [_get_system_message()]

    draft = state.get("draft", {})
    if draft and any(v for v in draft.values() if v):
        draft_context = HumanMessage(
            content=f"[SYSTEM: Current form state — do not repeat this to the user]\n{json.dumps(draft, indent=2)}"
        )
        messages.append(draft_context)

    messages.extend(state["messages"])

    response = invoke_with_fallback(messages, tools=ALL_TOOLS)
    return {"messages": [response]}


def route_after_model(state: AgentState) -> Literal["tools", "__end__"]:
    """Route to tools node if the LLM made tool calls, otherwise end."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


def process_tool_results(state: AgentState) -> dict:
    """After tools execute, extract patches and merge into the pending_patch."""
    pending_patch = dict(state.get("pending_patch", {}))
    suggested_followups = list(state.get("suggested_followups", []))
    tool_calls_made = list(state.get("tool_calls_made", []))

    # Look at the last messages for tool results
    for msg in reversed(state["messages"]):
        if not isinstance(msg, ToolMessage):
            break
        try:
            result = json.loads(msg.content)
            action = result.get("action", "")
            tool_calls_made.append(action)

            if action in ("log_interaction", "edit_interaction"):
                patch = result.get("patch", {})
                pending_patch.update(patch)

            elif action == "add_material_or_sample":
                patch = result.get("patch", {})
                # For materials and samples, we APPEND to existing lists
                if "materialsShared" in patch:
                    existing = list(pending_patch.get("materialsShared", state.get("draft", {}).get("materials_shared", [])) or [])
                    existing.extend(patch["materialsShared"])
                    pending_patch["materialsShared"] = list(set(existing))  # dedupe
                if "samplesDistributed" in patch:
                    existing = list(pending_patch.get("samplesDistributed", state.get("draft", {}).get("samples_distributed", [])) or [])
                    existing.extend(patch["samplesDistributed"])
                    pending_patch["samplesDistributed"] = existing

            elif action == "suggest_followups":
                context = result.get("context", {})
                # The actual suggestions come from the LLM's next response
                # Store context so we know suggestions were requested
                pass

            elif action == "schedule_followup":
                followup = result.get("followup", {})
                if followup:
                    suggested_followups.append(followup)

        except (json.JSONDecodeError, AttributeError):
            continue

    return {
        "pending_patch": pending_patch,
        "suggested_followups": suggested_followups,
        "tool_calls_made": tool_calls_made,
    }


def call_model_final(state: AgentState) -> dict:
    """Generate a final conversational reply after tools have run."""
    messages = [_get_system_message()]

    pending_patch = state.get("pending_patch", {})
    if pending_patch:
        messages.append(HumanMessage(
            content=(
                "[SYSTEM: The form was updated. Summarize what you changed for the user. "
                "Do not mention internal tool names.]\n"
                f"{json.dumps(pending_patch, indent=2)}"
            )
        ))

    messages.extend(state["messages"])
    response = invoke_with_fallback(messages)
    return {"messages": [response]}


def build_graph() -> StateGraph:
    """Build and compile the LangGraph agent graph."""
    tool_node = ToolNode(ALL_TOOLS)

    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("agent", call_model)
    graph.add_node("tools", tool_node)
    graph.add_node("process_results", process_tool_results)
    graph.add_node("respond", call_model_final)

    # Entry
    graph.set_entry_point("agent")

    # Edges
    graph.add_conditional_edges("agent", route_after_model, {
        "tools": "tools",
        END: END,
    })
    graph.add_edge("tools", "process_results")
    graph.add_edge("process_results", "respond")
    graph.add_edge("respond", END)

    return graph.compile()


# Singleton compiled graph
agent_graph = build_graph()
