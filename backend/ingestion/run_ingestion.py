"""
Ingestion pipeline: fetch public URLs → extract text → LLM parse → store TacticSignals.

Usage:
  python -m ingestion.run_ingestion                          # all reservoirs
  python -m ingestion.run_ingestion --reservoir "Rutland Water"
  python -m ingestion.run_ingestion --dry-run                # extract text only, no LLM/DB
"""
import argparse
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import init_db, SessionLocal
from app.models.db_models import Reservoir, SourceDocument, TacticSignal
from ingestion.sources import RESERVOIR_SOURCES
from ingestion.extractor import fetch_text
from ingestion.llm_parser import extract_signals


def ingest_reservoir(db, reservoir_name: str, dry_run: bool = False) -> int:
    """Returns number of signals stored."""
    sources = RESERVOIR_SOURCES.get(reservoir_name, [])
    if not sources:
        print(f"  No sources configured for {reservoir_name} — skipping")
        return 0

    if not dry_run:
        reservoir = db.query(Reservoir).filter(Reservoir.name == reservoir_name).first()
        if not reservoir:
            print(f"  ERROR: Reservoir not found in DB: {reservoir_name}")
            return 0
    else:
        reservoir = None

    total = 0
    for source_cfg in sources:
        url = source_cfg["url"]
        print(f"  Fetching: {url}")
        try:
            text = fetch_text(url)
        except Exception as e:
            print(f"    Failed: {e}")
            continue

        if len(text) < 100:
            print(f"    Too little text ({len(text)} chars) — skipping")
            continue

        print(f"    {len(text)} chars extracted", end="")

        if dry_run:
            print(f"\n    [dry-run] Would run LLM extraction")
            print(f"    Text preview: {text[:200]}...")
            continue

        print(" — running LLM extraction...")
        signals_data = extract_signals(text, reservoir_name)
        print(f"    {len(signals_data)} signals extracted")

        if not signals_data:
            continue

        # Store source document
        doc = SourceDocument(
            reservoir_id=reservoir.id,
            title=source_cfg.get("title", url[:100]),
            source_type=source_cfg.get("source_type", "article"),
            publisher=source_cfg.get("publisher"),
            url=url,
            publication_date=source_cfg.get("publication_date"),
            raw_text=text,
            trust_rating=source_cfg.get("trust_rating", 0.5),
        )
        db.add(doc)
        db.flush()

        # Store signals
        for sig_data in signals_data:
            sig = TacticSignal(
                reservoir_id=reservoir.id,
                source_doc_id=doc.id,
                condition_tags=json.dumps(sig_data.get("condition_tags", [])),
                season_tags=json.dumps(sig_data.get("season_tags", [])),
                wind_tags=json.dumps(sig_data.get("wind_tags", [])),
                bank_zone_tags=json.dumps(sig_data.get("bank_zone_tags", [])),
                depth_min_m=sig_data.get("depth_min_m"),
                depth_max_m=sig_data.get("depth_max_m"),
                line_type=sig_data.get("line_type"),
                fly_patterns=json.dumps(sig_data.get("fly_patterns", [])),
                retrieve_style=sig_data.get("retrieve_style"),
                tactic_summary=sig_data.get("tactic_summary", ""),
                evidence_snippet=sig_data.get("evidence_snippet", ""),
                confidence_weight=float(sig_data.get("confidence_weight", 0.5)),
                recency_weight=0.7,
            )
            db.add(sig)
            total += 1

        db.commit()
        print(f"    Stored {len(signals_data)} signals for {reservoir_name}")

    return total


def main():
    parser = argparse.ArgumentParser(description="Ingest public sources into TacticSignals")
    parser.add_argument("--reservoir", help="Run for specific reservoir only")
    parser.add_argument("--dry-run", action="store_true", help="Extract text only, no LLM or DB writes")
    args = parser.parse_args()

    if not args.dry_run:
        init_db()

    db = None if args.dry_run else SessionLocal()

    try:
        reservoir_names = [args.reservoir] if args.reservoir else list(RESERVOIR_SOURCES.keys())

        total_signals = 0
        for name in reservoir_names:
            print(f"\nIngesting: {name}")
            if db:
                total_signals += ingest_reservoir(db, name, dry_run=False)
            else:
                ingest_reservoir(db, name, dry_run=True)

        print(f"\nIngestion complete. Total signals stored: {total_signals}")
    finally:
        if db:
            db.close()


if __name__ == "__main__":
    main()
