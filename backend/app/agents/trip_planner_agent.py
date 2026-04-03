from __future__ import annotations

from dataclasses import dataclass

from app.models.schemas import Attraction, Hotel, TripPlan, TripPlanRequest, WeatherInfo
from app.services.trip_planner_service import TripPlannerService


@dataclass
class PlannerAgent:
    service: TripPlannerService

    def run(
        self,
        request: TripPlanRequest,
        attractions: list[Attraction],
        weather_info: list[WeatherInfo],
        hotel: Hotel,
    ) -> TripPlan:
        meals = self.service.search_meals(request)
        narrative = self.service.generate_narrative(request, weather_info, attractions, hotel, meals)
        return self.service.compose_trip_plan(request, attractions, weather_info, hotel, meals, narrative)


@dataclass
class AttractionSearchAgent:
    service: TripPlannerService

    def run(self, request: TripPlanRequest) -> list[Attraction]:
        return self.service.search_attractions(request)


@dataclass
class WeatherQueryAgent:
    service: TripPlannerService

    def run(self, request: TripPlanRequest) -> list[WeatherInfo]:
        return self.service.query_weather(request)


@dataclass
class HotelAgent:
    service: TripPlannerService

    def run(self, request: TripPlanRequest) -> Hotel:
        return self.service.recommend_hotel(request)


class TripPlannerAgent:
    def __init__(self) -> None:
        self.service = TripPlannerService()
        self.attraction_agent = AttractionSearchAgent(self.service)
        self.weather_agent = WeatherQueryAgent(self.service)
        self.hotel_agent = HotelAgent(self.service)
        self.planner_agent = PlannerAgent(self.service)

    def plan_trip(self, request: TripPlanRequest) -> TripPlan:
        attractions = self.attraction_agent.run(request)
        weather_info = self.weather_agent.run(request)
        hotel = self.hotel_agent.run(request)
        return self.planner_agent.run(request, attractions, weather_info, hotel)
