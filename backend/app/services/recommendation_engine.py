"""
Deterministic recommendation engine.
No LLM on the hot path. Scores TacticSignals against current conditions.
"""
import json
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy.orm import Session

from app.models.db_models import TacticSignal, CachedRecommendation
from app.models.schemas import CurrentConditions, RecommendationOut, EvidenceItem


def _tags(field: str) -> list[str]:
    try:
        return json.loads(field or "[]")
    except Exception:
        return []


def _confidence_label(score: float) -> str:
    if score >= 0.70: return "High"
    if score >= 0.45: return "Medium"
    return "Low"


def _tag_match_score(signal_tags: list[str], condition_value: str) -> float:
    """Returns 1.0 if condition matches a tag, 0.5 if no tags (matches all), 0.0 if tags present but no match."""
    if not signal_tags:
        return 0.5  # neutral — signal applies to all conditions
    if condition_value in signal_tags:
        return 1.0
    return 0.0


def _score_signal(signal: TacticSignal, cond: CurrentConditions) -> float:
    season_tags = _tags(signal.season_tags)
    # Hard filter: must match season if tagged
    if season_tags and cond.season not in season_tags:
        return 0.0

    season_score = _tag_match_score(season_tags, cond.season)
    light_score = _tag_match_score(_tags(signal.condition_tags), cond.light_level)
    wind_score = _tag_match_score(_tags(signal.wind_tags), cond.wind_band)
    wind_dir_score = _tag_match_score(_tags(signal.wind_tags), cond.wind_direction_label)
    wind_combined = max(wind_score, wind_dir_score)

    base = (season_score * 0.40) + (light_score * 0.35) + (wind_combined * 0.25)
    return base * signal.confidence_weight * signal.recency_weight


def _build_depth_range(sig: TacticSignal) -> Optional[str]:
    if sig.depth_min_m is not None and sig.depth_max_m is not None:
        return f"{sig.depth_min_m:.0f}–{sig.depth_max_m:.0f}m"
    if sig.depth_min_m is not None:
        return f"~{sig.depth_min_m:.0f}m+"
    return None


def _build_what_to_do(sig: TacticSignal, cond: CurrentConditions) -> str:
    flies = _tags(sig.fly_patterns)
    fly_str = ", ".join(flies[:2]) if flies else "appropriate patterns"
    depth = _build_depth_range(sig)
    line = sig.line_type or "floating"
    retrieve = sig.retrieve_style or "slow figure-of-eight"
    zone_tags = _tags(sig.bank_zone_tags)
    zone_hint = f" near the {zone_tags[0]}" if zone_tags else ""
    depth_hint = f" at {depth} depth" if depth else ""

    return (
        f"Fish a {line} line{depth_hint}{zone_hint}. "
        f"Use {fly_str} on a {retrieve} retrieve."
    )


def _build_why(sig: TacticSignal, cond: CurrentConditions) -> str:
    return (
        f"In {cond.season} with {cond.light_level} conditions and a {cond.wind_band} "
        f"{cond.wind_direction_label} wind ({cond.temp_band} temperatures), trout at this "
        f"water tend to {sig.tactic_summary}. "
        f"This pattern is supported by local angler records."
    )


def _make_cache_key(reservoir_id: int, cond: CurrentConditions) -> str:
    key_str = f"{reservoir_id}:{cond.season}:{cond.wind_band}:{cond.wind_direction_label}:{cond.temp_band}:{cond.light_level}"
    return hashlib.sha256(key_str.encode()).hexdigest()[:32]


def _are_duplicate_tactics(a: TacticSignal, b: TacticSignal) -> bool:
    """True if two signals represent essentially the same tactic."""
    if a.line_type != b.line_type:
        return False
    flies_a = set(_tags(a.fly_patterns))
    flies_b = set(_tags(b.fly_patterns))
    return len(flies_a & flies_b) >= 2


def generate_recommendations(
    db: Session,
    reservoir_id: int,
    cond: CurrentConditions,
    use_cache: bool = True,
) -> tuple[list[RecommendationOut], bool]:

    # Check cache
    cache_key = _make_cache_key(reservoir_id, cond)
    if use_cache:
        cached = db.query(CachedRecommendation).filter(
            CachedRecommendation.cache_key == cache_key,
            CachedRecommendation.expires_at > datetime.now(timezone.utc),
        ).first()
        if cached:
            return [RecommendationOut(**r) for r in json.loads(cached.recommendations)], True

    # Load all signals for this reservoir
    signals = db.query(TacticSignal).filter(TacticSignal.reservoir_id == reservoir_id).all()
    if not signals:
        return _generic_fallback(cond), False

    # Score and filter zeros
    scored = [(s, _score_signal(s, cond)) for s in signals]
    scored = [(s, score) for s, score in scored if score > 0.0]
    scored.sort(key=lambda x: x[1], reverse=True)

    # Deduplicate: pick top 3 distinct tactics
    selected: list[tuple[TacticSignal, float]] = []
    for sig, score in scored:
        if len(selected) >= 3:
            break
        if any(_are_duplicate_tactics(sig, prev) for prev, _ in selected):
            continue
        selected.append((sig, score))

    if not selected:
        return _generic_fallback(cond), False

    # Build output
    results: list[RecommendationOut] = []
    for rank, (sig, score) in enumerate(selected, start=1):
        evidence_items: list[EvidenceItem] = []
        if sig.source_document:
            doc = sig.source_document
            evidence_items.append(EvidenceItem(
                snippet=sig.evidence_snippet,
                source_title=doc.title,
                source_url=doc.url,
                source_type=doc.source_type,
                publication_date=doc.publication_date,
                trust_rating=doc.trust_rating,
            ))

        bank_tags = _tags(sig.bank_zone_tags)
        zone = ", ".join(t.title() for t in bank_tags[:2]) if bank_tags else None
        fly_list = _tags(sig.fly_patterns)

        rec = RecommendationOut(
            rank=rank,
            title=f"{(sig.line_type or 'Floating line').title()} — {fly_list[0] if fly_list else 'nymphs'}",
            what_to_do=_build_what_to_do(sig, cond),
            why_it_works=_build_why(sig, cond),
            confidence=_confidence_label(score),
            confidence_score=round(score, 3),
            zone=zone,
            depth_range=_build_depth_range(sig),
            line=sig.line_type,
            flies=fly_list,
            retrieve=sig.retrieve_style,
            evidence_items=evidence_items,
        )
        results.append(rec)

    # Write to cache
    expires = datetime.now(timezone.utc) + timedelta(hours=2)
    existing = db.query(CachedRecommendation).filter(
        CachedRecommendation.cache_key == cache_key
    ).first()
    if existing:
        existing.recommendations = json.dumps([r.model_dump() for r in results])
        existing.weather_snapshot = cond.model_dump_json()
        existing.expires_at = expires
    else:
        db.add(CachedRecommendation(
            reservoir_id=reservoir_id,
            cache_key=cache_key,
            recommendations=json.dumps([r.model_dump() for r in results]),
            weather_snapshot=cond.model_dump_json(),
            expires_at=expires,
        ))
    db.commit()

    return results, False


def _generic_fallback(cond: CurrentConditions) -> list[RecommendationOut]:
    """Generic stillwater heuristics when no reservoir-specific signals exist."""
    return [RecommendationOut(
        rank=1,
        title="General stillwater approach",
        what_to_do=_generic_what(cond),
        why_it_works=_generic_why(cond),
        confidence="Low",
        confidence_score=0.3,
        zone=None,
        depth_range=_generic_depth(cond),
        line=_generic_line(cond),
        flies=_generic_flies(cond),
        retrieve=_generic_retrieve(cond),
        evidence_items=[EvidenceItem(
            snippet="No reservoir-specific public reports found. This suggestion is based on general stillwater trout patterns.",
            source_title="General stillwater heuristics",
            source_url=None,
            source_type="heuristic",
            publication_date=None,
            trust_rating=0.3,
        )],
    )]


def _generic_depth(cond: CurrentConditions) -> str:
    if cond.light_level == "bright": return "3–6m"
    if cond.season in ("spring", "winter"): return "2–5m"
    return "0.5–3m"


def _generic_line(cond: CurrentConditions) -> str:
    if cond.light_level == "bright": return "Di3"
    if cond.season in ("summer", "autumn"): return "intermediate"
    return "floating"


def _generic_flies(cond: CurrentConditions) -> list[str]:
    if cond.season == "spring": return ["Buzzer (size 14)", "Diawl Bach (size 12)"]
    if cond.season == "summer": return ["Daddy Long Legs (size 10)", "Sedge (size 12)"]
    if cond.season == "autumn": return ["Appetiser (size 8)", "Minky (size 10)"]
    return ["Buzzer (size 14)", "PTN (size 12)"]


def _generic_retrieve(cond: CurrentConditions) -> str:
    if cond.light_level == "bright": return "Slow figure-of-eight or static"
    return "Slow to medium figure-of-eight"


def _generic_what(cond: CurrentConditions) -> str:
    line = _generic_line(cond)
    flies = _generic_flies(cond)
    depth = _generic_depth(cond)
    return (
        f"Fish a {line} line at {depth} depth. "
        f"Try {', '.join(flies[:2])} on a {_generic_retrieve(cond)} retrieve. "
        f"Focus on windward banks where food concentrates."
    )


def _generic_why(cond: CurrentConditions) -> str:
    return (
        f"In {cond.season} with {cond.light_level} light and a {cond.wind_band} "
        f"{cond.wind_direction_label} wind, standard stillwater patterns suggest "
        f"{_generic_depth(cond)} depth with a {_generic_line(cond)} line. "
        f"No venue-specific records are available for this water — treat this as a starting point."
    )
