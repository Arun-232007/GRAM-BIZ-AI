from fastapi import APIRouter

from app.services.ai_engine.financial_structure import get_schemes
from app.services.ai_engine.location_lookup import get_businesses, get_locations

router = APIRouter()


@router.get(
    "/locations",
    summary="Supported Reference Locations",
    description="Returns locations available in the local mapping dataset.",
)
def list_locations():
    return {"locations": get_locations()}


@router.get(
    "/businesses",
    summary="Business Categories",
    description="Returns supported business categories with baseline risk and margin metadata.",
)
def list_businesses():
    return {"businesses": get_businesses()}


@router.get(
    "/schemes",
    summary="Government Financing Schemes",
    description="Returns loan scheme configurations loaded from schemes.json.",
)
def list_schemes():
    return {"schemes": get_schemes()}
