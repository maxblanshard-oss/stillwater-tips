import math
from typing import Optional
from sqlalchemy.orm import Session
from app.models.db_models import Reservoir


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance in km."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def find_nearest(db: Session, lat: float, lng: float, radius_km: float = 25.0) -> Optional[tuple[Reservoir, float]]:
    reservoirs = db.query(Reservoir).all()
    best: Optional[tuple[Reservoir, float]] = None
    for r in reservoirs:
        dist = haversine_km(lat, lng, r.lat, r.lng)
        if dist <= radius_km and (best is None or dist < best[1]):
            best = (r, dist)
    return best
