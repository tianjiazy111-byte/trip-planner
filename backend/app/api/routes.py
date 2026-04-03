from __future__ import annotations

from fastapi import APIRouter

from app.agents.trip_planner_agent import TripPlannerAgent
from app.config import get_settings
from app.models.schemas import TripPlan, TripPlanRequest
from app.services.city_feature_service import (
    get_city_feature_search_config,
    get_curated_city_feature_image,
    normalize_city,
)
from app.services.unsplash_service import UnsplashService

router = APIRouter(prefix="/trip", tags=["trip"])

settings = get_settings()
trip_planner_agent = TripPlannerAgent()
unsplash_service = UnsplashService(settings.unsplash_access_key)

FALLBACK_HOTEL_IMAGE = (
    "https://images.unsplash.com/photo-1566073771259-6a8506099945"
    "?auto=format&fit=crop&w=1200&q=80"
)
FALLBACK_ATTRACTION_IMAGE = (
    "https://images.unsplash.com/photo-1502602898657-3e91760cbb34"
    "?auto=format&fit=crop&w=1200&q=80"
)
FALLBACK_CITY_IMAGE = (
    "https://images.unsplash.com/photo-1508050919630-b135583b29ab"
    "?auto=format&fit=crop&w=1600&q=80"
)

@router.post("/plan", response_model=TripPlan)
async def create_trip_plan(request: TripPlanRequest) -> TripPlan:
    trip_plan = trip_planner_agent.plan_trip(request)

    if not trip_plan.city_feature_image_url:
        curated_city_feature = get_curated_city_feature_image(request.city)
        city_feature_search = get_city_feature_search_config(request.city)
        trip_plan.city_feature_image_url = (
            curated_city_feature.image_url if curated_city_feature else None
        ) or (
            unsplash_service.get_ranked_photo_url(
                city_feature_search["queries"],
                city_feature_search["keywords"],
            )
            or FALLBACK_CITY_IMAGE
        )

    for day in trip_plan.days:
        if day.hotel and not day.hotel.image_url:
            day.hotel.image_url = unsplash_service.get_photo_url_from_queries(
                [
                    f"{day.hotel.name} hotel interior",
                    f"{request.city} hotel lobby",
                    f"{request.city} accommodation",
                ]
            ) or FALLBACK_HOTEL_IMAGE

    for day in trip_plan.days:
        for attraction in day.attractions:
            if attraction.image_url:
                continue
            attraction.image_url = unsplash_service.get_ranked_photo_url(
                [
                    f"{attraction.name} {trip_plan.city}",
                    f"{attraction.name} landmark",
                    f"{trip_plan.city} attraction",
                ],
                [attraction.name.lower(), normalize_city(trip_plan.city).lower()],
            ) or FALLBACK_ATTRACTION_IMAGE

    return trip_plan


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
