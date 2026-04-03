from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from itertools import cycle
from typing import Iterable

from app.config import get_settings
from app.models.schemas import Attraction, Budget, DayPlan, Hotel, Meal, TripPlan, TripPlanRequest, WeatherInfo, build_date_range
from app.services.amap_service import AmapService
from app.services.deepseek_service import DeepSeekService, TripNarrative


def _ensure_length(items: list, length: int) -> list:
    if not items:
        return []
    if len(items) >= length:
        return items[:length]
    iterator = cycle(items)
    result = list(items)
    while len(result) < length:
        result.append(next(iterator))
    return result[:length]


def _group_into_days(items: list, day_count: int, per_day: int) -> list[list]:
    if day_count <= 0:
        return []
    groups: list[list] = [[] for _ in range(day_count)]
    if not items:
        return groups

    for index in range(day_count):
        start = index * per_day
        chunk = items[start : start + per_day]
        if not chunk:
            chunk = items[index::day_count][:per_day]
        groups[index] = _ensure_length(chunk or items[:per_day], per_day)
    return groups


def _calculate_budget(days: list[DayPlan], hotel_nights: int) -> Budget:
    total_attractions = sum(item.ticket_price for day in days for item in day.attractions)
    total_hotels = sum(day.hotel.estimated_cost for day in days if day.hotel) // max(len(days), 1) * hotel_nights
    total_meals = sum(item.estimated_cost for day in days for item in day.meals)
    total_transportation = len(days) * 80
    return Budget(
        total_attractions=total_attractions,
        total_hotels=total_hotels,
        total_meals=total_meals,
        total_transportation=total_transportation,
    )


@dataclass
class TripPlannerService:
    amap_service: AmapService
    deepseek_service: DeepSeekService

    def __init__(
        self,
        amap_service: AmapService | None = None,
        deepseek_service: DeepSeekService | None = None,
    ) -> None:
        settings = get_settings()
        self.amap_service = amap_service or AmapService(settings.amap_api_key)
        self.deepseek_service = deepseek_service or DeepSeekService(
            settings.deepseek_api_key,
            settings.deepseek_base_url,
            settings.deepseek_model,
        )

    def search_attractions(self, request: TripPlanRequest) -> list[Attraction]:
        return self.amap_service.resolve_attractions(
            city=request.city,
            preferences=request.preferences,
            limit=max(request.days * 4, 8),
        )

    def query_weather(self, request: TripPlanRequest) -> list[WeatherInfo]:
        weather = self.amap_service.get_weather(request.city, request.days)
        return _ensure_length(weather, request.days)

    def recommend_hotel(self, request: TripPlanRequest) -> Hotel:
        hotels = self.amap_service.resolve_hotels(
            city=request.city,
            budget=request.budget,
            accommodation=request.accommodation,
            limit=3,
        )
        return hotels[0]

    def search_meals(self, request: TripPlanRequest) -> list[Meal]:
        return self.amap_service.resolve_meals(
            city=request.city,
            preferences=request.preferences,
            limit=max(request.days * 3, 6),
        )

    def generate_narrative(
        self,
        request: TripPlanRequest,
        weather_info: list[WeatherInfo],
        attractions: list[Attraction],
        hotel: Hotel,
        meals: list[Meal],
    ) -> TripNarrative:
        return self.deepseek_service.generate_narrative(
            request=request,
            weather_info=weather_info,
            attractions=attractions,
            hotel=hotel,
            meals=meals,
        )

    def compose_trip_plan(
        self,
        request: TripPlanRequest,
        attractions: list[Attraction],
        weather_info: list[WeatherInfo],
        hotel: Hotel,
        meals: list[Meal],
        narrative: TripNarrative,
    ) -> TripPlan:
        day_count = request.days
        date_list = build_date_range(request.start_date, day_count)
        attraction_groups = _group_into_days(attractions, day_count, 3)
        meal_groups = _group_into_days(meals, day_count, 3)
        weather_groups = _ensure_length(weather_info, day_count)

        day_plans: list[DayPlan] = []
        for index, current_date in enumerate(date_list):
            day_plans.append(
                DayPlan(
                    date=current_date,
                    day_index=index,
                    description=narrative.day_descriptions[index] if index < len(narrative.day_descriptions) else f"第 {index + 1} 天围绕 {request.preferences} 主题安排。",
                    transportation=request.transportation,
                    accommodation=request.accommodation,
                    hotel=hotel,
                    attractions=attraction_groups[index] if index < len(attraction_groups) else [],
                    meals=meal_groups[index] if index < len(meal_groups) else [],
                )
            )

        hotel_nights = max(day_count - 1, 1)
        budget = _calculate_budget(day_plans, hotel_nights)
        return TripPlan(
            city=request.city,
            start_date=request.start_date,
            end_date=(date.fromisoformat(request.start_date) + timedelta(days=day_count - 1)).isoformat(),
            days=day_plans,
            weather_info=weather_groups,
            overall_suggestions=narrative.overall_suggestions,
            budget=budget,
            packing_tips=narrative.packing_tips,
        )

    def build_trip_plan(self, request: TripPlanRequest) -> TripPlan:
        attractions = self.search_attractions(request)
        weather_info = self.query_weather(request)
        hotel = self.recommend_hotel(request)
        meals = self.search_meals(request)
        narrative = self.generate_narrative(request, weather_info, attractions, hotel, meals)
        return self.compose_trip_plan(request, attractions, weather_info, hotel, meals, narrative)
