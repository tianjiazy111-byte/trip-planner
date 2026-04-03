from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class Location(BaseModel):
    longitude: float = Field(..., ge=-180, le=180, description="??")
    latitude: float = Field(..., ge=-90, le=90, description="??")


class Attraction(BaseModel):
    name: str = Field(..., description="????")
    address: str = Field(..., description="??")
    location: Location = Field(..., description="?????")
    visit_duration: int = Field(..., gt=0, description="??????(??)")
    description: str = Field(..., description="????")
    category: Optional[str] = Field(default="??", description="????")
    rating: Optional[float] = Field(default=None, ge=0, le=5, description="??")
    image_url: Optional[str] = Field(default=None, description="??URL")
    ticket_price: int = Field(default=0, ge=0, description="????(?)")


class Meal(BaseModel):
    type: str = Field(..., description="????")
    name: str = Field(..., description="????")
    address: Optional[str] = Field(default=None, description="??")
    location: Optional[Location] = Field(default=None, description="?????")
    description: Optional[str] = Field(default=None, description="??")
    estimated_cost: int = Field(default=0, ge=0, description="????(?)")


class Hotel(BaseModel):
    name: str = Field(..., description="????")
    address: str = Field(default="", description="????")
    location: Optional[Location] = Field(default=None, description="????")
    price_range: str = Field(default="", description="????")
    rating: str = Field(default="", description="??")
    distance: str = Field(default="", description="??????")
    type: str = Field(default="", description="????")
    image_url: Optional[str] = Field(default=None, description="????URL")
    estimated_cost: int = Field(default=0, ge=0, description="????(?/?)")


class Budget(BaseModel):
    total_attractions: int = Field(default=0, ge=0, description="???????")
    total_hotels: int = Field(default=0, ge=0, description="?????")
    total_meals: int = Field(default=0, ge=0, description="?????")
    total_transportation: int = Field(default=0, ge=0, description="?????")
    total: int = Field(default=0, ge=0, description="???")

    @model_validator(mode="after")
    def sync_total(self) -> "Budget":
        computed = (
            self.total_attractions
            + self.total_hotels
            + self.total_meals
            + self.total_transportation
        )
        if not self.total:
            self.total = computed
        return self


class DayPlan(BaseModel):
    date: str = Field(..., description="??")
    day_index: int = Field(..., ge=0, description="???")
    description: str = Field(..., description="??????")
    transportation: str = Field(..., description="????")
    accommodation: str = Field(..., description="????")
    hotel: Optional[Hotel] = Field(default=None, description="????")
    attractions: list[Attraction] = Field(default_factory=list, description="????")
    meals: list[Meal] = Field(default_factory=list, description="????")


class WeatherInfo(BaseModel):
    date: str = Field(..., description="??")
    day_weather: str = Field(..., description="????")
    night_weather: str = Field(..., description="????")
    day_temp: int = Field(..., description="????(???)")
    night_temp: int = Field(..., description="????(???)")
    wind_direction: str = Field(..., description="??")
    wind_power: str = Field(..., description="??")

    @field_validator("day_temp", "night_temp", mode="before")
    @classmethod
    def parse_temperature(cls, value: object) -> int:
        if isinstance(value, str):
            cleaned = value.replace("?", "").replace("?C", "").replace("?", "").strip()
            try:
                return int(cleaned)
            except ValueError:
                return 0
        if isinstance(value, (int, float)):
            return int(value)
        return 0


class TripPlanRequest(BaseModel):
    city: str = Field(..., min_length=1, description="?????")
    start_date: str = Field(..., description="????")
    end_date: str = Field(..., description="????")
    days: int = Field(..., ge=1, le=30, description="????")
    preferences: str = Field(..., min_length=1, description="????")
    budget: str = Field(..., min_length=1, description="????")
    transportation: str = Field(..., min_length=1, description="????")
    accommodation: str = Field(..., min_length=1, description="????")

    @model_validator(mode="after")
    def validate_dates(self) -> "TripPlanRequest":
        start = date.fromisoformat(self.start_date)
        end = date.fromisoformat(self.end_date)
        if end < start:
            raise ValueError("end_date must be on or after start_date")
        return self


class TripPlan(BaseModel):
    city: str = Field(..., description="?????")
    start_date: str = Field(..., description="????")
    end_date: str = Field(..., description="????")
    days: list[DayPlan] = Field(default_factory=list, description="????")
    weather_info: list[WeatherInfo] = Field(default_factory=list, description="????")
    overall_suggestions: str = Field(..., description="????")
    budget: Optional[Budget] = Field(default=None, description="????")
    packing_tips: list[str] = Field(default_factory=list, description="????")
    city_feature_image_url: Optional[str] = Field(default=None, description="??????URL")


def build_date_range(start_date: str, day_count: int) -> list[str]:
    start = date.fromisoformat(start_date)
    return [(start + timedelta(days=index)).isoformat() for index in range(day_count)]
