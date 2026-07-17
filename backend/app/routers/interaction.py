"""Interaction router — CRUD for interaction drafts.

POST /api/interaction           — Create a new draft
GET  /api/interaction/{id}      — Get interaction with all related data
PATCH /api/interaction/{id}/log — Finalize (draft → logged)
"""

from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.models import Interaction, MaterialShared, SampleDistributed, Followup

router = APIRouter(prefix="/api", tags=["interaction"])


class InteractionOut(BaseModel):
    id: int
    hcpName: str
    interactionType: str
    date: str
    time: str
    attendees: list
    topicsDiscussed: str
    materialsShared: list
    samplesDistributed: list
    sentiment: str
    outcomes: str
    followUpActions: list
    aiSuggestedFollowups: list
    status: str

    class Config:
        from_attributes = True


def _interaction_to_dict(interaction: Interaction) -> dict:
    """Convert Interaction ORM object to frontend-ready dict."""
    followups = [
        {
            "id": f.id,
            "description": f.description,
            "dueDate": f.due_date.isoformat() if f.due_date else None,
            "status": f.status,
        }
        for f in interaction.followups
    ]
    return {
        "id": interaction.id,
        "hcpName": interaction.hcp_name or "",
        "interactionType": interaction.interaction_type or "Meeting",
        "date": interaction.interaction_date.isoformat() if interaction.interaction_date else "",
        "time": interaction.interaction_time.strftime("%H:%M") if interaction.interaction_time else "",
        "attendees": interaction.attendees or [],
        "topicsDiscussed": interaction.topics_discussed or "",
        "materialsShared": [m.material_name for m in interaction.materials],
        "samplesDistributed": [
            {"name": s.sample_name, "quantity": s.quantity}
            for s in interaction.samples
        ],
        "sentiment": interaction.sentiment or "",
        "outcomes": interaction.outcomes or "",
        "followUpActions": (
            interaction.follow_up_actions.split("\n")
            if interaction.follow_up_actions
            else []
        ),
        "aiSuggestedFollowups": followups,
        "status": interaction.status or "draft",
    }


@router.post("/interaction")
async def create_interaction(db: Session = Depends(get_db)):
    """Create a new blank interaction draft."""
    interaction = Interaction(
        interaction_type="Meeting",
        interaction_date=date.today(),
        status="draft",
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return _interaction_to_dict(interaction)


@router.get("/interaction/{interaction_id}")
async def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Get an interaction with all its related data."""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return _interaction_to_dict(interaction)


@router.patch("/interaction/{interaction_id}/log")
async def log_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Finalize an interaction draft → logged status."""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    interaction.status = "logged"
    db.commit()
    db.refresh(interaction)
    return _interaction_to_dict(interaction)
