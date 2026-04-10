"""Seed the database with the 10 MVP reservoirs and mock tactic signals."""
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database import init_db, SessionLocal
from app.models.db_models import Reservoir, SourceDocument, TacticSignal

RESERVOIRS = [
    {
        "name": "Rutland Water",
        "region": "East Midlands",
        "lat": 52.6530, "lng": -0.6280,
        "area_hectares": 1255, "max_depth_m": 18,
        "notes": "England's largest man-made reservoir by surface area. Clear water, renowned for trophy browns and rainbows. North arm and Empingham arm both fish well. Dam wall area productive in spring.",
        "known_banks": ["North bank", "South bank", "Empingham arm", "Whitwell arm", "Dam wall", "Sailing club area"],
    },
    {
        "name": "Grafham Water",
        "region": "East of England",
        "lat": 52.2780, "lng": -0.3060,
        "area_hectares": 640, "max_depth_m": 18,
        "notes": "Classic Midlands trout reservoir. Windward banks consistently productive. West end shallow margins good for evening rises. Often fishes well from boat on the drift.",
        "known_banks": ["West bank", "East bank", "North shore", "Plummer car park bank", "Sanctuary", "Dam end"],
    },
    {
        "name": "Pitsford Water",
        "region": "East Midlands",
        "lat": 52.3170, "lng": -0.8940,
        "area_hectares": 360, "max_depth_m": 10,
        "notes": "Shallower Northamptonshire reservoir with rich buzzer hatches. Excellent early-season buzzer and dry fly fishing. Boat drifts over the shallower north end very productive.",
        "known_banks": ["North end", "South end", "Causeway bank", "Inlet area", "Dam bank"],
    },
    {
        "name": "Draycote Water",
        "region": "West Midlands",
        "lat": 52.3540, "lng": -1.4060,
        "area_hectares": 240, "max_depth_m": 20,
        "notes": "Warwickshire reservoir with clear water and good depth. Bank fishing very popular. Toft bank and Biggin bay known for consistent sport. Deep water close to some banks.",
        "known_banks": ["Toft bank", "Biggin bay", "Hensborough bank", "Dam bank", "Farborough bank"],
    },
    {
        "name": "Eyebrook Reservoir",
        "region": "East Midlands",
        "lat": 52.5560, "lng": -0.7210,
        "area_hectares": 160, "max_depth_m": 10,
        "notes": "Quiet Leicestershire reservoir. Reliable dry fly opportunities. Less bank pressure. Good for buzzers in spring. Boat drifts particularly effective.",
        "known_banks": ["North bank", "South bank", "Dam area", "Inlet"],
    },
    {
        "name": "Farmoor Reservoir",
        "region": "South East",
        "lat": 51.7560, "lng": -1.3940,
        "area_hectares": 120, "max_depth_m": 10,
        "notes": "Twin-reservoir complex near Oxford (F1 and F2). F2 is larger and deeper. Concrete banks mean bank fishing is accessible all round. Very popular day ticket venue.",
        "known_banks": ["F1 bank", "F2 bank", "F2 dam", "F2 north bank", "F2 south bank"],
    },
    {
        "name": "Chew Valley Lake",
        "region": "South West",
        "lat": 51.3560, "lng": -2.6190,
        "area_hectares": 490, "max_depth_m": 11,
        "notes": "Famous Somerset reservoir with wild brown trout fishing. Known for buzzer fishing and large sedge hatches. Herriott's Bay and the dam bank consistently good. Boat fishing very popular.",
        "known_banks": ["Herriott's Bay", "Dam bank", "Villice Bay", "Stratford hide area", "North bank"],
    },
    {
        "name": "Blagdon Lake",
        "region": "South West",
        "lat": 51.3350, "lng": -2.7190,
        "area_hectares": 145, "max_depth_m": 14,
        "notes": "Historic Somerset reservoir, first UK trout reservoir. Classic dry fly and buzzer water. Boat drifts across open water. Bank anglers focus on wave-washed shores.",
        "known_banks": ["North bank", "South bank", "Pump house area", "Dam bank", "Lodge bank"],
    },
    {
        "name": "Bewl Water",
        "region": "South East",
        "lat": 51.0540, "lng": 0.3850,
        "area_hectares": 320, "max_depth_m": 17,
        "notes": "Largest reservoir in South East England. Irregular shoreline with bays and points. Boat fishing dominant. Bank fishing from certain access points. Excellent summer sport.",
        "known_banks": ["Hook Straight", "Rosemary Lane", "Chingley Wood bank", "Dam area", "Inlet bays"],
    },
    {
        "name": "Carsington Water",
        "region": "East Midlands",
        "lat": 53.0640, "lng": -1.5960,
        "area_hectares": 220, "max_depth_m": 18,
        "notes": "Derbyshire reservoir opened 1992. Clear water and good depth. North bank and visitor centre area accessible for bank fishing. Boat fishing covers the whole water.",
        "known_banks": ["North bank", "Visitor centre area", "South bank", "Dam bank", "Sailing club area"],
    },
]

MOCK_SIGNALS_RUTLAND = [
    {
        "condition_tags": ["bright", "calm"],
        "season_tags": ["spring"],
        "wind_tags": ["calm", "light"],
        "bank_zone_tags": ["north bank", "dam wall"],
        "depth_min_m": 3.0, "depth_max_m": 6.0,
        "line_type": "Di3",
        "fly_patterns": ["Black Buzzer (size 12)", "Diawl Bach (size 14)", "Montana Nymph (size 10)"],
        "retrieve_style": "Slow figure-of-eight or static hang",
        "tactic_summary": "trout hold deep on bright calm days in clear water, feeding on buzzers in the mid-water column",
        "evidence_snippet": "On bright sunny days in early season, fish came consistently from 12-18ft down, using a Di3 and slow retrieve. Buzzers and Diawl Bachs outfished all other patterns.",
        "confidence_weight": 0.8, "recency_weight": 0.75,
    },
    {
        "condition_tags": ["overcast", "dull"],
        "season_tags": ["spring", "summer"],
        "wind_tags": ["light", "moderate"],
        "bank_zone_tags": ["north bank", "windward bank"],
        "depth_min_m": 0.5, "depth_max_m": 2.0,
        "line_type": "floating",
        "fly_patterns": ["Buzzer (size 14)", "CDC dry (size 14)", "Shipman's Buzzer (size 14)"],
        "retrieve_style": "Static or very slow figure-of-eight",
        "tactic_summary": "trout rise freely in overcast conditions, taking buzzers in the film or just below the surface on windward banks",
        "evidence_snippet": "Dull, overcast days saw fish moving freely and taking buzzers in the top 2ft. Windward shores were most productive with fish queuing up.",
        "confidence_weight": 0.85, "recency_weight": 0.8,
    },
    {
        "condition_tags": ["overcast", "dull", "bright"],
        "season_tags": ["summer", "autumn"],
        "wind_tags": ["moderate", "strong"],
        "bank_zone_tags": ["north bank", "south bank", "windward bank"],
        "depth_min_m": 0.3, "depth_max_m": 1.5,
        "line_type": "intermediate",
        "fly_patterns": ["Appetiser (size 8)", "Minky (size 10)", "Baby Perch (size 10)"],
        "retrieve_style": "Medium-fast strip with occasional pause",
        "tactic_summary": "in autumn fry-feeding trout move shallow and fast, smashing fry patterns stripped through the top foot of water near windward banks",
        "evidence_snippet": "Fry feeders were smashing Appetisers in the autumn on Rutland's south bank. Best on a fast figure-of-eight just under the surface.",
        "confidence_weight": 0.75, "recency_weight": 0.7,
    },
    {
        "condition_tags": ["overcast", "dull", "calm"],
        "season_tags": ["spring"],
        "wind_tags": ["calm", "light"],
        "bank_zone_tags": ["dam wall", "empingham arm"],
        "depth_min_m": 1.0, "depth_max_m": 3.0,
        "line_type": "intermediate",
        "fly_patterns": ["Diawl Bach (size 12)", "PTN (size 14)", "Hare's Ear (size 12)"],
        "retrieve_style": "Slow figure-of-eight",
        "tactic_summary": "early-season trout in calm conditions respond well to nymph patterns on an intermediate line around the dam wall where they congregate post-stocking",
        "evidence_snippet": "Rutland dam wall fishes well in April on a slow intermediate, Diawl Bachs and PTNs accounting for most fish in the first weeks of season.",
        "confidence_weight": 0.7, "recency_weight": 0.65,
    },
    {
        "condition_tags": ["bright", "overcast"],
        "season_tags": ["summer"],
        "wind_tags": ["moderate", "strong", "SW", "W"],
        "bank_zone_tags": ["north bank"],
        "depth_min_m": 1.5, "depth_max_m": 4.0,
        "line_type": "intermediate",
        "fly_patterns": ["Daddy Long Legs (size 10)", "Sedge (size 12)", "Hopper (size 12)"],
        "retrieve_style": "Slow figure-of-eight, occasional twitch",
        "tactic_summary": "SW winds in summer push terrestrials and sedge onto the north bank; trout intercept them in the wave-disturbed water",
        "evidence_snippet": "SW wind days in July: north bank fished brilliantly on Daddy Long Legs and Hoppers, fish in the top 3ft on an intermediate.",
        "confidence_weight": 0.75, "recency_weight": 0.7,
    },
]


def seed(force: bool = False):
    init_db()
    db = SessionLocal()
    try:
        existing = db.query(Reservoir).count()
        if existing > 0 and not force:
            print(f"Database already has {existing} reservoirs. Use --force to reseed.")
            return

        if force:
            db.query(TacticSignal).delete()
            db.query(SourceDocument).delete()
            db.query(Reservoir).delete()
            db.commit()

        # Seed reservoirs
        reservoir_map = {}
        for r_data in RESERVOIRS:
            r = Reservoir(
                name=r_data["name"],
                region=r_data["region"],
                lat=r_data["lat"],
                lng=r_data["lng"],
                area_hectares=r_data.get("area_hectares"),
                max_depth_m=r_data.get("max_depth_m"),
                notes=r_data.get("notes"),
                known_banks=json.dumps(r_data.get("known_banks", [])),
            )
            db.add(r)
            db.flush()
            reservoir_map[r.name] = r.id
            print(f"  Seeded: {r.name}")

        # Seed mock source doc for Rutland
        mock_doc = SourceDocument(
            reservoir_id=reservoir_map["Rutland Water"],
            title="Rutland Water Tactic Library (Mock Seed Data)",
            source_type="mock",
            publisher="StillWater Tips Dev",
            url=None,
            publication_date="2024-01-01",
            raw_text="Mock seed data for development and testing.",
            trust_rating=0.7,
        )
        db.add(mock_doc)
        db.flush()

        # Seed mock signals for Rutland
        for sig_data in MOCK_SIGNALS_RUTLAND:
            sig = TacticSignal(
                reservoir_id=reservoir_map["Rutland Water"],
                source_doc_id=mock_doc.id,
                condition_tags=json.dumps(sig_data["condition_tags"]),
                season_tags=json.dumps(sig_data["season_tags"]),
                wind_tags=json.dumps(sig_data["wind_tags"]),
                bank_zone_tags=json.dumps(sig_data["bank_zone_tags"]),
                depth_min_m=sig_data["depth_min_m"],
                depth_max_m=sig_data["depth_max_m"],
                line_type=sig_data["line_type"],
                fly_patterns=json.dumps(sig_data["fly_patterns"]),
                retrieve_style=sig_data["retrieve_style"],
                tactic_summary=sig_data["tactic_summary"],
                evidence_snippet=sig_data["evidence_snippet"],
                confidence_weight=sig_data["confidence_weight"],
                recency_weight=sig_data["recency_weight"],
            )
            db.add(sig)

        db.commit()
        print(f"\nSeeded {len(RESERVOIRS)} reservoirs and {len(MOCK_SIGNALS_RUTLAND)} mock signals for Rutland Water.")
    finally:
        db.close()


if __name__ == "__main__":
    import sys
    force = "--force" in sys.argv
    seed(force=force)
