"""
Curated public source URLs per reservoir.
All sources are publicly accessible without login.

Usage: Add more URLs here to expand the knowledge library.
Run: python -m ingestion.run_ingestion --reservoir "Rutland Water"
"""

RESERVOIR_SOURCES: dict[str, list[dict]] = {
    "Rutland Water": [
        {
            "url": "https://rutlandflyfishing.co.uk/fishing-at-rutland/",
            "title": "Fishing at Rutland Water - Rutland Fly Fishing",
            "source_type": "article",
            "trust_rating": 0.8,
        },
        {
            "url": "https://www.anglersnet.co.uk/forums/viewtopic.php?t=29831",
            "title": "Rutland Water tactics forum discussion",
            "source_type": "forum_post",
            "trust_rating": 0.6,
        },
    ],
    "Grafham Water": [
        {
            "url": "https://www.grafhamtroutfishery.co.uk/fly-fishing/",
            "title": "Grafham Water fly fishing guide",
            "source_type": "article",
            "trust_rating": 0.85,
        },
    ],
    "Pitsford Water": [
        {
            "url": "https://www.flyfishersinternational.co.uk/pitsford-water-trout-fishery/",
            "title": "Pitsford Water trout fishery guide",
            "source_type": "article",
            "trust_rating": 0.7,
        },
    ],
    "Draycote Water": [
        {
            "url": "https://www.draycotewater.co.uk/fly-fishing/",
            "title": "Draycote Water fishing",
            "source_type": "article",
            "trust_rating": 0.8,
        },
    ],
    "Eyebrook Reservoir": [],
    "Farmoor Reservoir": [
        {
            "url": "https://www.thameswater.co.uk/farmoor",
            "title": "Farmoor Reservoir fishing",
            "source_type": "article",
            "trust_rating": 0.75,
        },
    ],
    "Chew Valley Lake": [
        {
            "url": "https://www.bristolwater.co.uk/leisure/fishing/chew-valley-lake/",
            "title": "Chew Valley Lake fishing - Bristol Water",
            "source_type": "article",
            "trust_rating": 0.85,
        },
    ],
    "Blagdon Lake": [
        {
            "url": "https://www.bristolwater.co.uk/leisure/fishing/blagdon-lake/",
            "title": "Blagdon Lake fishing - Bristol Water",
            "source_type": "article",
            "trust_rating": 0.85,
        },
    ],
    "Bewl Water": [
        {
            "url": "https://www.bewlwater.co.uk/fishing/",
            "title": "Bewl Water fishing guide",
            "source_type": "article",
            "trust_rating": 0.8,
        },
    ],
    "Carsington Water": [
        {
            "url": "https://www.stwater.co.uk/in-your-area/carsington-water/fishing/",
            "title": "Carsington Water fly fishing - Severn Trent",
            "source_type": "article",
            "trust_rating": 0.8,
        },
    ],
}

# HOW TO EXPAND:
# 1. Find a public page with specific tactical advice for a reservoir
# 2. Add it to the list above with an appropriate trust_rating
# 3. Run: python -m ingestion.run_ingestion --reservoir "Name"
#
# Good sources:
# - Official fishery pages (trust 0.8-0.9)
# - Club catch reports (trust 0.7-0.85)
# - Fly fishing forums (trust 0.5-0.65)
# - Magazine articles (trust 0.65-0.8)
