import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.db_models import Reservoir
from app.models.schemas import ReservoirOut, NearestReservoirResponse
from app.services.geo import find_nearest
from app.auth import require_token

router = APIRouter(prefix="/api/v1/reservoirs", tags=["reservoirs"])


def _to_out(r: Reservoir) -> ReservoirOut:
    return ReservoirOut(
        id=r.id, name=r.name, region=r.region,
        lat=r.lat, lng=r.lng,
        area_hectares=r.area_hectares, max_depth_m=r.max_depth_m,
        notes=r.notes,
        known_banks=json.loads(r.known_banks or "[]"),
    )


@router.get("", response_model=list[ReservoirOut], dependencies=[Depends(require_token)])
def list_reservoirs(db: Session = Depends(get_db)):
    return [_to_out(r) for r in db.query(Reservoir).order_by(Reservoir.name).all()]


@router.get("/nearest", response_model=NearestReservoirResponse, dependencies=[Depends(require_token)])
def nearest_reservoir(
    lat: float = Query(...), lng: float = Query(...),
    radius_km: float = Query(default=25.0),
    db: Session = Depends(get_db),
):
    result = find_nearest(db, lat, lng, radius_km)
    if not result:
        raise HTTPException(status_code=404, detail="No known reservoir within radius")
    reservoir, dist = result
    return NearestReservoirResponse(reservoir=_to_out(reservoir), distance_km=round(dist, 2))


@router.get("/{reservoir_id}", response_model=ReservoirOut, dependencies=[Depends(require_token)])
def get_reservoir(reservoir_id: int, db: Session = Depends(get_db)):
    r = db.query(Reservoir).filter(Reservoir.id == reservoir_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Reservoir not found")
    return _to_out(r)
