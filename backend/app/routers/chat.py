"""Chat router — the main entry point for AI-driven interaction logging.

POST /api/chat
  body: { interaction_id: int, message: str }
  → invokes LangGraph agent
  → returns { reply: str, form_patch: dict, suggested_followups: list }
"""

import json
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from app.db.session import get_db
from app.models.models import Interaction, ChatMessage, MaterialShared, SampleDistributed, Followup
from app.agent.graph import agent_graph
from app.agent.state import build_initial_state

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    interaction_id: int
    message: str


class ChatResponse(BaseModel):
    reply: str
    form_patch: dict = {}
    suggested_followups: list = []


def _interaction_to_draft(interaction: Interaction) -> dict:
    """Convert a DB interaction row to a draft dict."""
    return {
        "hcp_name": interaction.hcp_name or "",
        "interaction_type": interaction.interaction_type or "Meeting",
        "date": interaction.interaction_date.isoformat() if interaction.interaction_date else "",
        "time": interaction.interaction_time.strftime("%H:%M") if interaction.interaction_time else "",
        "attendees": interaction.attendees or [],
        "topics_discussed": interaction.topics_discussed or "",
        "materials_shared": [m.material_name for m in interaction.materials],
        "samples_distributed": [
            {"name": s.sample_name, "quantity": s.quantity}
            for s in interaction.samples
        ],
        "sentiment": interaction.sentiment or "",
        "outcomes": interaction.outcomes or "",
        "follow_up_actions": interaction.follow_up_actions.split("\n") if interaction.follow_up_actions else [],
    }


def _load_chat_history(db: Session, interaction_id: int) -> list:
    """Load chat history from DB as LangChain message objects."""
    messages_db = (
        db.query(ChatMessage)
        .filter(ChatMessage.interaction_id == interaction_id)
        .order_by(ChatMessage.created_at)
        .all()
    )
    messages = []
    for msg in messages_db:
        if msg.role == "user":
            messages.append(HumanMessage(content=msg.content))
        elif msg.role == "assistant":
            messages.append(AIMessage(content=msg.content))
    return messages


def _apply_patch_to_db(db: Session, interaction: Interaction, patch: dict):
    """Apply a form patch to the database interaction row."""
    from datetime import datetime as dt

    if "hcpName" in patch:
        interaction.hcp_name = patch["hcpName"]
    if "interactionType" in patch:
        interaction.interaction_type = patch["interactionType"]
    if "date" in patch and patch["date"]:
        try:
            interaction.interaction_date = date.fromisoformat(patch["date"])
        except ValueError:
            pass
    if "time" in patch and patch["time"]:
        try:
            from datetime import time as t
            parts = patch["time"].split(":")
            interaction.interaction_time = t(int(parts[0]), int(parts[1]))
        except (ValueError, IndexError):
            pass
    if "attendees" in patch:
        interaction.attendees = patch["attendees"]
    if "topicsDiscussed" in patch:
        interaction.topics_discussed = patch["topicsDiscussed"]
    if "sentiment" in patch:
        interaction.sentiment = patch["sentiment"]
    if "outcomes" in patch:
        interaction.outcomes = patch["outcomes"]
    if "followUpActions" in patch:
        interaction.follow_up_actions = "\n".join(patch["followUpActions"]) if isinstance(patch["followUpActions"], list) else patch["followUpActions"]

    # Handle materials — append new ones
    if "materialsShared" in patch:
        existing_names = {m.material_name for m in interaction.materials}
        for name in patch["materialsShared"]:
            if name not in existing_names:
                interaction.materials.append(MaterialShared(material_name=name))

    # Handle samples — append new ones
    if "samplesDistributed" in patch:
        existing_names = {s.sample_name for s in interaction.samples}
        for sample in patch["samplesDistributed"]:
            s_name = sample.get("name", sample) if isinstance(sample, dict) else sample
            s_qty = sample.get("quantity", 1) if isinstance(sample, dict) else 1
            if s_name not in existing_names:
                interaction.samples.append(
                    SampleDistributed(sample_name=s_name, quantity=s_qty)
                )

    db.commit()
    db.refresh(interaction)


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    """Process a chat message through the LangGraph agent."""

    # 1. Load interaction from DB
    interaction = db.query(Interaction).filter(Interaction.id == req.interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    # 2. Save user message to DB
    db.add(ChatMessage(
        interaction_id=req.interaction_id,
        role="user",
        content=req.message,
    ))
    db.commit()

    # 3. Build agent state
    draft = _interaction_to_draft(interaction)
    chat_history = _load_chat_history(db, req.interaction_id)

    # Add the new user message
    chat_history.append(HumanMessage(content=req.message))

    state = build_initial_state(
        interaction_id=req.interaction_id,
        draft=draft,
        messages=chat_history,
    )

    # 4. Run the LangGraph agent
    try:
        result = agent_graph.invoke(state)
    except Exception as e:
        # Save error as assistant message
        error_reply = f"I'm sorry, I encountered an error processing your request. Please try again. (Error: {str(e)[:200]})"
        db.add(ChatMessage(
            interaction_id=req.interaction_id,
            role="assistant",
            content=error_reply,
        ))
        db.commit()
        return ChatResponse(reply=error_reply, form_patch={}, suggested_followups=[])

    # 5. Extract the final reply from the last AIMessage
    reply = ""
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage) and msg.content and not getattr(msg, "tool_calls", None):
            reply = msg.content
            break

    if not reply:
        reply = "I've updated the interaction form based on your input."

    # 6. Get the aggregated patch
    form_patch = result.get("pending_patch", {})
    suggested_followups = result.get("suggested_followups", [])

    # 7. Apply patch to database
    if form_patch:
        _apply_patch_to_db(db, interaction, form_patch)

    # 8. Handle scheduled followups
    for followup in suggested_followups:
        desc = followup.get("description", "")
        due = followup.get("due_date")
        if desc:
            due_date = None
            if due:
                try:
                    due_date = date.fromisoformat(due)
                except ValueError:
                    pass
            db.add(Followup(
                interaction_id=req.interaction_id,
                description=desc,
                due_date=due_date,
                status="scheduled",
            ))
    db.commit()

    # 9. Save assistant reply to DB
    db.add(ChatMessage(
        interaction_id=req.interaction_id,
        role="assistant",
        content=reply,
    ))
    db.commit()

    # 10. Build response — merge DB-level materials/samples into patch for frontend
    # Reload interaction for current state
    db.refresh(interaction)
    full_patch = dict(form_patch)
    full_patch["materialsShared"] = [m.material_name for m in interaction.materials]
    full_patch["samplesDistributed"] = [
        {"name": s.sample_name, "quantity": s.quantity}
        for s in interaction.samples
    ]

    return ChatResponse(
        reply=reply,
        form_patch=full_patch,
        suggested_followups=suggested_followups,
    )
