import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import Reservoir
from app.models.schemas import RecommendationResponse, ReservoirOut
from app.services.weather import fetch_conditions
from app.services.recommendation_engine import generate_recommendations
from app.auth import require_token

router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])


def _reservoir_out(r: Reservoir) -> ReservoirOut:
    return ReservoirOut(
        id=r.id, name=r.name, region=r.region,
        lat=r.lat, lng=r.lng,
        area_hectares=r.area_hectares, max_depth_m=r.max_depth_m,
        notes=r.notes,
        known_banks=json.loads(r.known_banks or "[]"),
    )


@router.get("", response_model=RecommendationResponse, dependencies=[Depends(require_token)])
async def get_recommendations(
    reservoir_id: int = Query(..., description="Reservoir ID from /api/v1/reservoirs"),
    db: Session = Depends(get_db),
):
    reservoir = db.query(Reservoir).filter(Reservoir.id == reservoir_id).first()
    if not reservoir:
        raise HTTPException(status_code=404, detail="Reservoir not found")

    conditions = await fetch_conditions(reservoir.lat, reservoir.lng)
    recommendations, cache_hit = generate_recommendations(db, reservoir_id, conditions)

    return RecommendationResponse(
        reservoir=_reservoir_out(reservoir),
        conditions=conditions,
        recommendations=recommendations,
        cache_hit=cache_hit,
        generated_at=datetime.now(timezone.utc).isoformat(),
    )
