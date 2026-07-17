"""HCP router — search/autocomplete.

GET /api/hcp/search?q=  — Search HCPs by name prefix
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.models import HCP

router = APIRouter(prefix="/api", tags=["hcp"])


@router.get("/hcp/search")
async def search_hcps(q: str = Query("", min_length=0), db: Session = Depends(get_db)):
    """Search HCPs by name (case-insensitive prefix match)."""
    if not q:
        hcps = db.query(HCP).limit(20).all()
    else:
        hcps = (
            db.query(HCP)
            .filter(HCP.name.ilike(f"%{q}%"))
            .limit(20)
            .all()
        )
    return [
        {"id": h.id, "name": h.name, "specialty": h.specialty}
        for h in hcps
    ]
