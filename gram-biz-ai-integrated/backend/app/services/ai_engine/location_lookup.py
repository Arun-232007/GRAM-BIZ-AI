"""
Resolves a user's (location, business_category) into real market context
using the reference datasets (locations.json, competitors.json,
businesses.json, market_data.json).

Uses normalized hash-map indexes built once at module load for O(1) exact
lookups, with a substring fallback for free-form strings like
"Pollachi, Coimbatore, Tamil Nadu".
"""

import json

from app import config


def _load(filename):
    path = config.DATA_DIR / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _norm(value) -> str:
    return (value or "").strip().lower()


_locations = _load("locations.json")
_competitors = _load("competitors.json")
_businesses = _load("businesses.json")
_market_data = _load("market_data.json")

# O(1) lookup indexes keyed by normalized names/categories.
_LOCATION_INDEX: dict[str, dict] = {}
for _loc in _locations:
    for _field in ("village", "block", "district"):
        _key = _norm(_loc.get(_field))
        if _key and _key not in _LOCATION_INDEX:
            _LOCATION_INDEX[_key] = _loc

_COMPETITOR_INDEX: dict[tuple[str, str], dict] = {
    (_norm(row.get("block")), _norm(row.get("category"))): row
    for row in _competitors
}

_MARKET_INDEX: dict[tuple[str, str], dict] = {
    (_norm(row.get("district")), _norm(row.get("category"))): row
    for row in _market_data
}

_BUSINESS_INDEX: dict[str, dict] = {
    _norm(row.get("category")): row
    for row in _businesses
}


def get_locations():
    return [dict(row) for row in _locations]


def get_businesses():
    return [dict(row) for row in _businesses]


def get_dataset_counts():
    return {
        "locations": len(_locations),
        "competitors": len(_competitors),
        "businesses": len(_businesses),
        "market_data": len(_market_data),
    }


def _find_location(location_query):
    """Match a user-typed location string against village/block/district fields."""
    query = _norm(location_query)
    if not query:
        return None
    exact = _LOCATION_INDEX.get(query)
    if exact is not None:
        return exact
    # Fallback: check comma-separated tokens (e.g. "Pollachi, Coimbatore, Tamil Nadu")
    for part in (p.strip() for p in query.split(",") if p.strip()):
        token_match = _LOCATION_INDEX.get(part)
        if token_match is not None:
            return token_match
    # Final fallback: substring match (e.g. "Sulur village")
    for loc in _locations:
        village = _norm(loc.get("village"))
        block = _norm(loc.get("block"))
        if (village and village in query) or (block and block in query):
            return loc
    return None


def _find_competitors(block, category):
    if not block:
        return None
    return _COMPETITOR_INDEX.get((_norm(block), _norm(category)))


def _find_market_data(district, category):
    if not district:
        return None
    return _MARKET_INDEX.get((_norm(district), _norm(category)))


def _find_business_meta(category):
    return _BUSINESS_INDEX.get(_norm(category))


def resolve_market_context(location, business_category):
    """
    Returns a fresh dict with:
      demand_level, competitors, estimated_customers,
      matched (bool - whether real data was found or defaults were used),
      business_notes (seasonality, common_risks, avg_gross_margin_pct if known)
    """
    loc = _find_location(location)
    block = loc.get("block") if loc else None
    district = loc.get("district") if loc else None
    population = loc.get("population") if loc else None

    comp_row = _find_competitors(block, business_category) if block else None
    market_row = _find_market_data(district, business_category) if district else None
    business_meta = _find_business_meta(business_category)

    matched = bool(loc and (comp_row or market_row))

    demand_level = market_row.get("demand_level", "MEDIUM").upper() if market_row else "MEDIUM"
    competitors = comp_row.get("estimated_competitor_count") if comp_row else 5

    # Rough estimated_customers proxy: a fraction of village/block population,
    # since we don't have real footfall data.
    estimated_customers = round(population * 0.05) if population else 0

    return {
        "matched": matched,
        "location_matched": loc.get("village") if loc else None,
        "district": district,
        "demand_level": demand_level,
        "competitors": competitors,
        "estimated_customers": estimated_customers,
        "saturation_level": comp_row.get("saturation_level") if comp_row else None,
        "avg_local_price": market_row.get("avg_local_price") if market_row else None,
        "purchasing_power_index": market_row.get("purchasing_power_index") if market_row else None,
        "common_risks": list(business_meta.get("common_risks", [])) if business_meta else [],
        "seasonality": business_meta.get("seasonality") if business_meta else None,
        "avg_gross_margin_pct": business_meta.get("avg_gross_margin_pct") if business_meta else None,
    }
