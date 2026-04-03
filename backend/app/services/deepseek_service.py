from __future__ import annotations

from dataclasses import dataclass
import json
import logging
import re
from typing import Any

import requests

from app.models.schemas import TripPlanRequest, WeatherInfo

logger = logging.getLogger(__name__)


@dataclass
class TripNarrative:
    overall_suggestions: str
    day_descriptions: list[str]
    packing_tips: list[str]


class DeepSeekService:
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.model = model

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate_narrative(
        self,
        request: TripPlanRequest,
        weather_info: list[WeatherInfo],
        attractions: list[Any],
        hotel: Any,
        meals: list[Any],
    ) -> TripNarrative:
        if not self.is_configured():
            return self._fallback_narrative(request, weather_info)

        prompt = self._build_prompt(request, weather_info, attractions, hotel, meals)
        try:
            payload = self._request_chat(prompt)
            content = self._extract_content(payload)
            data = self._parse_json_object(content)
            if data:
                return TripNarrative(
                    overall_suggestions=str(data.get("overall_suggestions", "")).strip() or self._fallback_narrative(request, weather_info).overall_suggestions,
                    day_descriptions=self._normalize_list(data.get("day_descriptions"), request.days),
                    packing_tips=self._normalize_list(data.get("packing_tips"), 4),
                )
        except Exception as exc:  # noqa: BLE001
            logger.warning("DeepSeek narrative failed: %s", exc)

        return self._fallback_narrative(request, weather_info)

    def _request_chat(self, prompt: str) -> dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "你是一个专业旅行规划助手。"
                            "请严格输出 JSON，不要输出 markdown 代码块。"
                            "JSON 需要包含 overall_suggestions, day_descriptions, packing_tips。"
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "temperature": 0.4,
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()

    def _build_prompt(
        self,
        request: TripPlanRequest,
        weather_info: list[WeatherInfo],
        attractions: list[Any],
        hotel: Any,
        meals: list[Any],
    ) -> str:
        weather_text = [
            {
                "date": item.date,
                "day_weather": item.day_weather,
                "night_weather": item.night_weather,
                "day_temp": item.day_temp,
                "night_temp": item.night_temp,
            }
            for item in weather_info[: request.days]
        ]
        attraction_text = [
            {
                "name": item.name,
                "address": getattr(item, "address", ""),
                "category": getattr(item, "category", ""),
                "rating": getattr(item, "rating", None),
                "ticket_price": getattr(item, "ticket_price", 0),
            }
            for item in attractions
        ]
        meal_text = [
            {
                "name": item.name,
                "address": getattr(item, "address", ""),
                "estimated_cost": getattr(item, "estimated_cost", 0),
            }
            for item in meals
        ]
        hotel_text = {
            "name": getattr(hotel, "name", ""),
            "address": getattr(hotel, "address", ""),
            "price_range": getattr(hotel, "price_range", ""),
            "rating": getattr(hotel, "rating", ""),
            "distance": getattr(hotel, "distance", ""),
        }
        return (
            f"旅行请求：{request.model_dump_json(indent=2, ensure_ascii=False)}\n"
            f"天气数据：{json.dumps(weather_text, ensure_ascii=False)}\n"
            f"景点候选：{json.dumps(attraction_text, ensure_ascii=False)}\n"
            f"酒店候选：{json.dumps(hotel_text, ensure_ascii=False)}\n"
            f"餐饮候选：{json.dumps(meal_text, ensure_ascii=False)}\n"
            "请根据以上真实数据，输出一个适合该城市的旅行建议 JSON。"
            "day_descriptions 的长度需要等于旅行天数。"
        )

    def _extract_content(self, payload: dict[str, Any]) -> str:
        choices = payload.get("choices") or []
        if not choices:
            return ""
        message = choices[0].get("message") or {}
        return str(message.get("content", ""))

    def _parse_json_object(self, text: str) -> dict[str, Any] | None:
        if not text:
            return None
        match = re.search(r"\{.*\}", text, flags=re.S)
        candidate = match.group(0) if match else text
        try:
            return json.loads(candidate)
        except Exception:
            return None

    def _normalize_list(self, value: Any, length: int) -> list[str]:
        if isinstance(value, list):
            items = [self._format_list_item(item) for item in value if self._format_list_item(item)]
            if items:
                while len(items) < length:
                    items.append(items[-1])
                return items[:length]
        return ["建议保持节奏舒缓，合理安排休息。"] * length

    def _format_list_item(self, item: Any) -> str:
        if isinstance(item, dict):
            day_label = item.get("day") or item.get("title") or item.get("date") or ""
            parts: list[str] = []
            if day_label:
                parts.append(f"第{day_label}天" if isinstance(day_label, int) else str(day_label))
            for key in ("weather", "summary", "morning", "afternoon", "evening", "transportation_tips"):
                value = item.get(key)
                if value:
                    parts.append(str(value).strip())
            return "；".join(parts).strip("；")
        text = str(item).strip()
        return text

    def _fallback_narrative(self, request: TripPlanRequest, weather_info: list[WeatherInfo]) -> TripNarrative:
        weather_summary = "，".join(item.day_weather for item in weather_info[: request.days]) or "天气平稳"
        overall = (
            f"{request.city} 的这趟行程建议以 {request.preferences} 为主线，"
            f"交通方式选择 {request.transportation} 更方便。"
            f"未来天气关键词：{weather_summary}。"
            "建议每天预留 30 分钟机动时间，避免景点之间赶路太紧。"
        )
        day_descriptions = [f"第 {index + 1} 天围绕 {request.preferences} 主题安排。" for index in range(request.days)]
        packing_tips = [
            "带一双好走的鞋",
            "随身准备充电宝和雨具",
            "提前下载离线地图",
            "保留部分自由活动时间",
        ]
        return TripNarrative(
            overall_suggestions=overall,
            day_descriptions=day_descriptions,
            packing_tips=packing_tips,
        )
