from __future__ import annotations
from typing import Optional
from pydantic import BaseModel


class ReservoirOut(BaseModel):
    id: int
    name: str
    region: str
    lat: float
    lng: float
    area_hectares: Optional[float]
    max_depth_m: Optional[float]
    notes: Optional[str]
    known_banks: list[str]

    model_config = {"from_attributes": True}


class CurrentConditions(BaseModel):
    timestamp: str
    air_temp_c: float
    wind_speed_kph: float
    wind_direction_deg: float
    wind_direction_label: str
    cloud_cover_pct: float
    precipitation_mm: float
    pressure_hpa: Optional[float]
    season: str        # spring | summer | autumn | winter
    light_level: str   # bright | mixed | overcast
    time_of_day: str   # dawn | morning | midday | afternoon | dusk | night
    wind_band: str     # calm | light | moderate | strong | gale
    temp_band: str     # cold | cool | mild | warm


class EvidenceItem(BaseModel):
    snippet: str
    source_title: str
    source_url: Optional[str]
    source_type: str
    publication_date: Optional[str]
    trust_rating: float


class RecommendationOut(BaseModel):
    rank: int
    title: str
    what_to_do: str
    why_it_works: str
    confidence: str    # High | Medium | Low
    confidence_score: float
    zone: Optional[str]
    depth_range: Optional[str]
    line: Optional[str]
    flies: list[str]
    retrieve: Optional[str]
    evidence_items: list[EvidenceItem]


class RecommendationResponse(BaseModel):
    reservoir: ReservoirOut
    conditions: CurrentConditions
    recommendations: list[RecommendationOut]
    cache_hit: bool
    generated_at: str


class NearestReservoirResponse(BaseModel):
    reservoir: ReservoirOut
    distance_km: float
