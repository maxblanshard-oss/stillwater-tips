import json
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship

from app.database import Base


class Reservoir(Base):
    __tablename__ = "reservoir"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    region = Column(String(100), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    area_hectares = Column(Float)
    max_depth_m = Column(Float)
    notes = Column(Text)
    known_banks = Column(Text, default="[]")       # JSON array of strings
    coverage_metadata = Column(Text, default="{}")  # JSON object

    source_documents = relationship("SourceDocument", back_populates="reservoir")
    tactic_signals = relationship("TacticSignal", back_populates="reservoir")

    @property
    def known_banks_list(self):
        return json.loads(self.known_banks or "[]")


class SourceDocument(Base):
    __tablename__ = "source_document"

    id = Column(Integer, primary_key=True)
    reservoir_id = Column(Integer, ForeignKey("reservoir.id"))
    title = Column(String(500), nullable=False)
    source_type = Column(String(50), nullable=False)  # article | forum_post | club_report | blog
    publisher = Column(String(200))
    url = Column(Text)
    publication_date = Column(String(20))  # ISO date string, nullable
    raw_text = Column(Text, nullable=False)
    trust_rating = Column(Float, default=0.5)
    ingested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    reservoir = relationship("Reservoir", back_populates="source_documents")
    tactic_signals = relationship("TacticSignal", back_populates="source_document")


class TacticSignal(Base):
    __tablename__ = "tactic_signal"

    id = Column(Integer, primary_key=True)
    reservoir_id = Column(Integer, ForeignKey("reservoir.id"))
    source_doc_id = Column(Integer, ForeignKey("source_document.id"))

    # Tags stored as JSON arrays
    condition_tags = Column(Text, default="[]")   # ["overcast","bright","dull","calm"]
    season_tags = Column(Text, default="[]")      # ["spring","summer","autumn","winter"]
    wind_tags = Column(Text, default="[]")        # ["SW","W","light","strong","calm"]
    bank_zone_tags = Column(Text, default="[]")   # ["north bank","dam","inlet"]

    # Tactic details
    depth_min_m = Column(Float)
    depth_max_m = Column(Float)
    line_type = Column(String(50))                # floating | intermediate | Di3 | Di5
    fly_patterns = Column(Text, default="[]")    # JSON array of fly names
    retrieve_style = Column(String(200))
    tactic_summary = Column(Text, nullable=False)
    evidence_snippet = Column(Text, nullable=False)

    # Scoring
    confidence_weight = Column(Float, default=0.5)
    recency_weight = Column(Float, default=0.5)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    reservoir = relationship("Reservoir", back_populates="tactic_signals")
    source_document = relationship("SourceDocument", back_populates="tactic_signals")


class CachedRecommendation(Base):
    __tablename__ = "cached_recommendation"

    id = Column(Integer, primary_key=True)
    reservoir_id = Column(Integer, ForeignKey("reservoir.id"))
    cache_key = Column(String(64), nullable=False, unique=True)
    recommendations = Column(Text, nullable=False)   # JSON blob
    weather_snapshot = Column(Text, nullable=False)  # JSON
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=False)
