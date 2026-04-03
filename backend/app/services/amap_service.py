from __future__ import annotations

from dataclasses import dataclass
from itertools import cycle
import logging
from typing import Any

import requests

from app.models.schemas import Attraction, Hotel, Location, Meal, WeatherInfo

logger = logging.getLogger(__name__)


CITY_FALLBACKS: dict[str, dict[str, Any]] = {
    "北京": {"adcode": "110000", "location": "116.4074,39.9042"},
    "上海": {"adcode": "310000", "location": "121.4737,31.2304"},
    "杭州": {"adcode": "330100", "location": "120.1551,30.2741"},
    "西安": {"adcode": "610100", "location": "108.9398,34.3416"},
    "成都": {"adcode": "510100", "location": "104.0665,30.5728"},
    "深圳": {"adcode": "440300", "location": "114.0579,22.5431"},
    "广州": {"adcode": "440100", "location": "113.2644,23.1291"},
}

ATTRACTION_KEYWORDS = {
    "历史": ["博物馆", "古迹", "文化街区"],
    "文化": ["博物馆", "文化街区", "艺术中心"],
    "自然": ["公园", "景区", "湖"],
    "亲子": ["科普馆", "动物园", "主题乐园"],
    "美食": ["美食街", "夜市", "特色餐厅"],
}

HOTEL_KEYWORDS = {
    "经济": "经济型酒店",
    "舒适": "舒适型酒店",
    "豪华": "豪华酒店",
    "亲子": "亲子酒店",
}

MEAL_KEYWORDS = ["餐厅", "特色小吃", "美食", "咖啡馆"]

WEATHER_FALLBACK = [
    {"dayweather": "晴", "nightweather": "晴", "daytemp": "28", "nighttemp": "18", "daywind": "东风", "daypower": "3级"},
    {"dayweather": "多云", "nightweather": "多云", "daytemp": "26", "nighttemp": "17", "daywind": "南风", "daypower": "2级"},
    {"dayweather": "小雨", "nightweather": "阴", "daytemp": "24", "nighttemp": "16", "daywind": "北风", "daypower": "2级"},
    {"dayweather": "晴", "nightweather": "晴间多云", "daytemp": "30", "nighttemp": "20", "daywind": "西南风", "daypower": "3级"},
]


@dataclass
class CityContext:
    city: str
    adcode: str
    location: tuple[float, float]


class AmapService:
    def __init__(self, api_key: str, base_url: str = "https://restapi.amap.com") -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")

    def _request(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("AMAP_API_KEY is missing")
        response = requests.get(
            f"{self.base_url}{path}",
            params={**params, "key": self.api_key, "output": "JSON"},
            timeout=15,
        )
        response.raise_for_status()
        return response.json()

    def resolve_city(self, city: str) -> CityContext:
        fallback = CITY_FALLBACKS.get(city, {"adcode": "", "location": "116.3974,39.9042"})
        try:
            payload = self._request("/v3/geocode/geo", {"address": city, "city": city})
            geocodes = payload.get("geocodes", [])
            if geocodes:
                geocode = geocodes[0]
                location_text = geocode.get("location") or fallback["location"]
                lon_text, lat_text = location_text.split(",")
                return CityContext(
                    city=city,
                    adcode=str(geocode.get("adcode") or fallback["adcode"]),
                    location=(float(lon_text), float(lat_text)),
                )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Amap geocode failed for %s: %s", city, exc)

        lon_text, lat_text = str(fallback["location"]).split(",")
        return CityContext(
            city=city,
            adcode=str(fallback["adcode"]),
            location=(float(lon_text), float(lat_text)),
        )

    def get_weather(self, city: str, days: int) -> list[WeatherInfo]:
        context = self.resolve_city(city)
        try:
            payload = self._request(
                "/v3/weather/weatherInfo",
                {"city": context.adcode or city, "extensions": "all"},
            )
            casts = payload.get("forecast", {}).get("casts") or payload.get("casts") or []
            if not casts:
                lives = payload.get("lives", [])
                if lives:
                    live = lives[0]
                    return [
                        WeatherInfo(
                            date=live.get("reporttime", "")[:10] or "",
                            day_weather=live.get("weather", "晴"),
                            night_weather=live.get("weather", "晴"),
                            day_temp=int(float(live.get("temperature", 0) or 0)),
                            night_temp=int(float(live.get("temperature", 0) or 0)),
                            wind_direction=live.get("winddirection", "东风"),
                            wind_power=live.get("windpower", "3级"),
                        )
                    ]
            result: list[WeatherInfo] = []
            for index, cast in enumerate(casts[: max(days, 1)]):
                result.append(
                    WeatherInfo(
                        date=cast.get("date", ""),
                        day_weather=cast.get("dayweather", "晴"),
                        night_weather=cast.get("nightweather", "晴"),
                        day_temp=self._to_int(cast.get("daytemp")),
                        night_temp=self._to_int(cast.get("nighttemp")),
                        wind_direction=cast.get("daywind") or cast.get("nightwind") or "东风",
                        wind_power=cast.get("daypower") or cast.get("nightpower") or "3级",
                    )
                )
            if result:
                return result
        except Exception as exc:  # noqa: BLE001
            logger.warning("Amap weather failed for %s: %s", city, exc)

        result: list[WeatherInfo] = []
        for index in range(days):
            fallback = WEATHER_FALLBACK[index % len(WEATHER_FALLBACK)]
            result.append(
                WeatherInfo(
                    date="",
                    day_weather=fallback["dayweather"],
                    night_weather=fallback["nightweather"],
                    day_temp=self._to_int(fallback["daytemp"]) - (index % 3),
                    night_temp=self._to_int(fallback["nighttemp"]) - (index % 2),
                    wind_direction=fallback["daywind"],
                    wind_power=fallback["daypower"],
                )
            )
        return result

    def search_pois(
        self,
        city: str,
        keywords: str,
        limit: int = 8,
        citylimit: bool = True,
    ) -> list[dict[str, Any]]:
        context = self.resolve_city(city)
        try:
            payload = self._request(
                "/v3/place/text",
                {
                    "keywords": keywords,
                    "city": context.adcode or city,
                    "citylimit": "true" if citylimit else "false",
                    "offset": min(max(limit, 1), 25),
                    "page": 1,
                    "extensions": "all",
                },
            )
            return payload.get("pois", [])[:limit]
        except Exception as exc:  # noqa: BLE001
            logger.warning("Amap place search failed for %s/%s: %s", city, keywords, exc)
            return []

    def resolve_attractions(self, city: str, preferences: str, limit: int) -> list[Attraction]:
        keywords = self._keywords_for_preferences(preferences)
        candidates: list[dict[str, Any]] = []
        for keyword in keywords:
            candidates.extend(self.search_pois(city, keyword, limit=max(3, limit // len(keywords) + 2)))

        if not candidates:
            return self._fallback_attractions(city, preferences, limit)

        deduped: dict[str, dict[str, Any]] = {}
        for item in candidates:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            deduped.setdefault(name, item)

        attractions: list[Attraction] = []
        context = self.resolve_city(city)
        for index, item in enumerate(list(deduped.values())[:limit]):
            location = self._parse_location(item.get("location")) or Location(
                longitude=context.location[0],
                latitude=context.location[1],
            )
            attraction = Attraction(
                name=str(item.get("name", f"{city}景点{index + 1}")),
                address=str(item.get("address", "")) or f"{city}市区",
                location=location,
                visit_duration=self._estimate_visit_minutes(item),
                description=self._build_poi_description(item, preferences),
                category=str(item.get("type", "")) or "景点",
                rating=self._extract_rating(item),
                ticket_price=self._estimate_attraction_price(item, preferences, index),
            )
            attractions.append(attraction)
        return attractions

    def resolve_hotels(self, city: str, budget: str, accommodation: str, limit: int = 3) -> list[Hotel]:
        keyword = HOTEL_KEYWORDS.get(
            next((key for key in HOTEL_KEYWORDS if key in (accommodation or budget)), "舒适"),
            "舒适型酒店",
        )
        candidates = self.search_pois(city, keyword, limit=limit)
        if not candidates:
            return [self._fallback_hotel(city, accommodation or budget)]

        hotels: list[Hotel] = []
        context = self.resolve_city(city)
        for item in candidates[:limit]:
            location = self._parse_location(item.get("location")) or Location(
                longitude=context.location[0],
                latitude=context.location[1],
            )
            hotels.append(
                Hotel(
                    name=str(item.get("name", f"{city}酒店")),
                    address=str(item.get("address", "")) or f"{city}核心城区",
                    location=location,
                    price_range=self._hotel_price_range(budget, item),
                    rating=f"{self._extract_rating(item):.1f}" if self._extract_rating(item) else "4.6",
                    distance=self._hotel_distance(item),
                    type=accommodation or budget,
                    estimated_cost=self._estimate_hotel_cost(budget, item),
                )
            )
        return hotels

    def resolve_meals(self, city: str, preferences: str, limit: int = 9) -> list[Meal]:
        candidates: list[dict[str, Any]] = []
        for keyword in MEAL_KEYWORDS:
            candidates.extend(self.search_pois(city, keyword, limit=max(3, limit // len(MEAL_KEYWORDS) + 1)))

        if not candidates:
            return self._fallback_meals(city, preferences, limit)

        deduped: dict[str, dict[str, Any]] = {}
        for item in candidates:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            deduped.setdefault(name, item)

        meals: list[Meal] = []
        context = self.resolve_city(city)
        for index, item in enumerate(list(deduped.values())[:limit]):
            location = self._parse_location(item.get("location")) or Location(
                longitude=context.location[0],
                latitude=context.location[1],
            )
            meals.append(
                Meal(
                    type="餐饮",
                    name=str(item.get("name", f"{city}餐饮{index + 1}")),
                    address=str(item.get("address", "")) or f"{city}美食聚集区",
                    location=location,
                    description=self._build_poi_description(item, preferences),
                    estimated_cost=self._estimate_meal_cost(item, preferences, index),
                )
            )
        return meals

    def _keywords_for_preferences(self, preferences: str) -> list[str]:
        matched: list[str] = []
        for key, keywords in ATTRACTION_KEYWORDS.items():
            if key in preferences:
                matched.extend(keywords)
        if not matched:
            matched = ["景区", "公园", "博物馆"]
        return matched

    def _build_poi_description(self, item: dict[str, Any], preferences: str) -> str:
        name = str(item.get("name", ""))
        address = str(item.get("address", "")) or "市区"
        category = str(item.get("type", "")) or "POI"
        return f"适合{preferences}主题的{category}，位于{address}，建议结合{name}安排半天到一天行程。"

    def _estimate_visit_minutes(self, item: dict[str, Any]) -> int:
        type_text = f"{item.get('type', '')} {item.get('name', '')}"
        if any(key in type_text for key in ["乐园", "景区", "古城", "公园"]):
            return 180
        if any(key in type_text for key in ["博物馆", "展览", "艺术"]):
            return 120
        return 90

    def _extract_rating(self, item: dict[str, Any]) -> float:
        biz_ext = item.get("biz_ext") or {}
        rating = biz_ext.get("rating") or item.get("rating")
        try:
            return float(rating)
        except Exception:
            return 0.0

    def _estimate_attraction_price(self, item: dict[str, Any], preferences: str, index: int) -> int:
        text = f"{item.get('name', '')} {item.get('type', '')} {preferences}"
        if any(key in text for key in ["乐园", "景区", "古城"]):
            base = 80
        elif any(key in text for key in ["博物馆", "艺术", "文化"]):
            base = 35
        elif any(key in text for key in ["公园", "广场", "街区"]):
            base = 15
        else:
            base = 25
        return base + (index % 3) * 10

    def _hotel_price_range(self, budget: str, item: dict[str, Any]) -> str:
        cost = self._estimate_hotel_cost(budget, item)
        return f"{max(cost - 80, 120)}-{cost + 140}元/晚"

    def _hotel_distance(self, item: dict[str, Any]) -> str:
        biz_ext = item.get("biz_ext") or {}
        if biz_ext.get("cost"):
            return "近核心商圈"
        return "距景点约1-3km"

    def _estimate_hotel_cost(self, budget: str, item: dict[str, Any]) -> int:
        if "豪华" in budget:
            return 780
        if "亲子" in budget:
            return 520
        if "经济" in budget:
            return 260
        return 420

    def _estimate_meal_cost(self, item: dict[str, Any], preferences: str, index: int) -> int:
        text = f"{item.get('name', '')} {item.get('type', '')} {preferences}"
        if any(key in text for key in ["夜市", "小吃", "烧烤", "美食街"]):
            base = 55
        elif any(key in text for key in ["咖啡", "茶", "简餐"]):
            base = 45
        else:
            base = 65
        return base + (index % 2) * 15

    def _fallback_attractions(self, city: str, preferences: str, limit: int) -> list[Attraction]:
        context = self.resolve_city(city)
        result: list[Attraction] = []
        keywords = self._keywords_for_preferences(preferences)
        for index in range(limit):
            keyword = keywords[index % len(keywords)]
            result.append(
                Attraction(
                    name=f"{city}{keyword}{index + 1}",
                    address=f"{city}市区核心区域",
                    location=Location(longitude=context.location[0], latitude=context.location[1]),
                    visit_duration=120,
                    description=f"适合{preferences}主题的{keyword}体验点。",
                    category=keyword,
                    rating=4.5,
                    ticket_price=25 + index * 10,
                )
            )
        return result

    def _fallback_hotel(self, city: str, accommodation: str) -> Hotel:
        context = self.resolve_city(city)
        return Hotel(
            name=f"{city}{accommodation or '舒适'}精选酒店",
            address=f"{city}核心商圈",
            location=Location(longitude=context.location[0], latitude=context.location[1]),
            price_range="260-520元/晚",
            rating="4.6",
            distance="距景点约2km",
            type=accommodation or "舒适",
            estimated_cost=420,
        )

    def _fallback_meals(self, city: str, preferences: str, limit: int) -> list[Meal]:
        context = self.resolve_city(city)
        result: list[Meal] = []
        for index in range(limit):
            result.append(
                Meal(
                    type="餐饮",
                    name=f"{city}特色餐厅{index + 1}",
                    address=f"{city}美食街区",
                    location=Location(longitude=context.location[0], latitude=context.location[1]),
                    description=f"适合{preferences}口味的餐饮建议。",
                    estimated_cost=60 + (index % 3) * 15,
                )
            )
        return result

    def _parse_location(self, location: Any) -> Location | None:
        if not location:
            return None
        if isinstance(location, dict):
            lon = location.get("longitude") or location.get("lon")
            lat = location.get("latitude") or location.get("lat")
            if lon is not None and lat is not None:
                return Location(longitude=float(lon), latitude=float(lat))
        if isinstance(location, str) and "," in location:
            lon_text, lat_text = location.split(",", 1)
            return Location(longitude=float(lon_text), latitude=float(lat_text))
        return None

    def _to_int(self, value: Any) -> int:
        try:
            return int(float(str(value)))
        except Exception:
            return 0
