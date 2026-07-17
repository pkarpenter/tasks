"""LangGraph agent state definitions."""

from typing import TypedDict, Optional, List, Annotated
from langgraph.graph import MessagesState
from langchain_core.messages import BaseMessage


class InteractionDraft(TypedDict, total=False):
    """Mirrors the interaction form fields on the frontend."""
    hcp_name: Optional[str]
    interaction_type: Optional[str]
    date: Optional[str]
    time: Optional[str]
    attendees: List[str]
    topics_discussed: Optional[str]
    materials_shared: List[str]
    samples_distributed: List[dict]
    sentiment: Optional[str]
    outcomes: Optional[str]
    follow_up_actions: List[str]


class AgentState(TypedDict):
    """Full state flowing through the LangGraph agent graph."""
    messages: list[BaseMessage]    # chat history (LangChain message objects)
    draft: InteractionDraft        # current form state
    pending_patch: dict            # fields changed this turn → sent to frontend
    tool_calls_made: list[str]     # track which tools have been called
    interaction_id: int            # DB row id
    suggested_followups: list[dict]  # follow-up suggestions for the frontend


def build_initial_state(interaction_id: int, draft: dict, messages: list) -> AgentState:
    """Build the initial AgentState for a new agent invocation."""
    return AgentState(
        messages=messages,
        draft=draft or {},
        pending_patch={},
        tool_calls_made=[],
        interaction_id=interaction_id,
        suggested_followups=[],
    )
