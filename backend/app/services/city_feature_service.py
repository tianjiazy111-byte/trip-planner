from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CityFeatureImage:
    city: str
    title: str
    image_url: str
    source: str = "curated"


CITY_ALIASES = {
    "\u5317\u4eac\u5e02": "\u5317\u4eac",
    "\u4e0a\u6d77\u5e02": "\u4e0a\u6d77",
    "\u676d\u5dde\u5e02": "\u676d\u5dde",
    "\u897f\u5b89\u5e02": "\u897f\u5b89",
    "\u6210\u90fd\u5e02": "\u6210\u90fd",
    "\u6df1\u5733\u5e02": "\u6df1\u5733",
    "\u5e7f\u5dde\u5e02": "\u5e7f\u5dde",
    "\u82cf\u5dde\u5e02": "\u82cf\u5dde",
    "\u5357\u4eac\u5e02": "\u5357\u4eac",
}

CITY_TRANSLATIONS = {
    "\u5317\u4eac": "Beijing",
    "\u4e0a\u6d77": "Shanghai",
    "\u676d\u5dde": "Hangzhou",
    "\u897f\u5b89": "Xi'an",
    "\u6210\u90fd": "Chengdu",
    "\u6df1\u5733": "Shenzhen",
    "\u5e7f\u5dde": "Guangzhou",
    "\u82cf\u5dde": "Suzhou",
    "\u5357\u4eac": "Nanjing",
}

CURATED_CITY_FEATURE_IMAGES: dict[str, CityFeatureImage] = {
    "\u5317\u4eac": CityFeatureImage(
        city="\u5317\u4eac",
        title="\u6545\u5bab",
        image_url="https://images.unsplash.com/photo-1610712836144-e855545f6bef?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwzfHxGb3JiaWRkZW4lMjBDaXR5JTIwQmVpamluZ3xlbnwxfDB8fHwxNzc1MjI2NDc2fDA&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u4e0a\u6d77": CityFeatureImage(
        city="\u4e0a\u6d77",
        title="\u5916\u6ee9",
        image_url="https://images.unsplash.com/photo-1723949140434-a53a8bb9f34c?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwxfHxUaGUlMjBCdW5kJTIwU2hhbmdoYWl8ZW58MXwwfHx8MTc3NTIyNjQ3NXww&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u676d\u5dde": CityFeatureImage(
        city="\u676d\u5dde",
        title="\u897f\u6e56",
        image_url="https://images.unsplash.com/photo-1747798678100-b7543940534c?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwzfHxXZXN0JTIwTGFrZSUyMEhhbmd6aG91fGVufDF8MHx8fDE3NzUyMjY2NzB8MA&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u897f\u5b89": CityFeatureImage(
        city="\u897f\u5b89",
        title="\u897f\u5b89\u57ce\u5899",
        image_url="https://images.unsplash.com/photo-1725933014999-e70ae6e57375?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwyfHxYaSUyN2FuJTIwQ2l0eSUyMFdhbGx8ZW58MXwwfHx8MTc3NTIyNjY3MXww&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u6210\u90fd": CityFeatureImage(
        city="\u6210\u90fd",
        title="\u592a\u53e4\u91cc",
        image_url="https://images.unsplash.com/photo-1765875485300-6af53913bb89?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwzfHxUYWlrb28lMjBMaSUyMENoZW5nZHV8ZW58MXwwfHx8MTc3NTIyNjY3NHww&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u6df1\u5733": CityFeatureImage(
        city="\u6df1\u5733",
        title="\u5e73\u5b89\u91d1\u878d\u4e2d\u5fc3",
        image_url="https://images.unsplash.com/photo-1634647626758-ad751a260e9f?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwxfHxTaGVuemhlbiUyMHNreWxpbmV8ZW58MXwwfHx8MTc3NTIyNjY3OHww&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u5e7f\u5dde": CityFeatureImage(
        city="\u5e7f\u5dde",
        title="\u5e7f\u5dde\u5854",
        image_url="https://images.unsplash.com/photo-1694610339155-43a9efb41fbf?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHw2fHxDYW50b24lMjBUb3dlciUyMEd1YW5nemhvdXxlbnwxfDB8fHwxNzc1MjI2Njc5fDA&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u82cf\u5dde": CityFeatureImage(
        city="\u82cf\u5dde",
        title="\u62d9\u653f\u56ed",
        image_url="https://images.unsplash.com/photo-1684999627915-eca0347c49e3?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHw2fHxIdW1ibGUlMjBBZG1pbmlzdHJhdG9yJTI3cyUyMEdhcmRlbiUyMFN1emhvdXxlbnwxfDB8fHwxNzc1MjI2NDc4fDA&ixlib=rb-4.1.0&q=80&w=1080",
    ),
    "\u5357\u4eac": CityFeatureImage(
        city="\u5357\u4eac",
        title="\u592b\u5b50\u5e99",
        image_url="https://images.unsplash.com/photo-1742200204392-e0f02ea02743?crop=entropy&cs=tinysrgb&fit=max&fm=jpg&ixid=M3w5MTQ1NjB8MHwxfHNlYXJjaHwxfHxDb25mdWNpdXMlMjBUZW1wbGUlMjBOYW5qaW5nfGVufDF8MHx8fDE3NzUyMjY2ODJ8MA&ixlib=rb-4.1.0&q=80&w=1080",
    ),
}

CITY_FEATURE_IMAGE_SEARCH: dict[str, dict[str, list[str]]] = {
    "\u5317\u4eac": {
        "queries": [
            "Forbidden City Beijing",
            "Temple of Heaven Beijing",
            "Tiananmen Beijing",
            "Beijing skyline",
        ],
        "keywords": [
            "beijing",
            "forbidden city",
            "tiananmen",
            "temple of heaven",
        ],
    },
    "\u4e0a\u6d77": {
        "queries": [
            "The Bund Shanghai",
            "Lujiazui Shanghai skyline",
            "Oriental Pearl Tower Shanghai",
            "Shanghai skyline",
        ],
        "keywords": [
            "shanghai",
            "the bund",
            "lujiazui",
            "oriental pearl",
            "pudong",
        ],
    },
    "\u676d\u5dde": {
        "queries": [
            "West Lake Hangzhou",
            "Leifeng Pagoda Hangzhou",
            "Hangzhou skyline",
            "Hangzhou landmark",
        ],
        "keywords": [
            "hangzhou",
            "west lake",
            "leifeng",
            "pagoda",
        ],
    },
    "\u897f\u5b89": {
        "queries": [
            "Xi'an City Wall",
            "Bell Tower Xi'an",
            "Xi'an skyline",
            "Xi'an landmark",
        ],
        "keywords": [
            "xian",
            "xi'an",
            "city wall",
            "bell tower",
        ],
    },
    "\u6210\u90fd": {
        "queries": [
            "Anshun Bridge Chengdu",
            "Taikoo Li Chengdu",
            "Chengdu skyline",
            "Chengdu landmark",
        ],
        "keywords": [
            "chengdu",
            "anshun bridge",
            "taikoo li",
            "jinli",
        ],
    },
    "\u6df1\u5733": {
        "queries": [
            "Ping An Finance Centre Shenzhen",
            "Shenzhen skyline",
            "Civic Center Shenzhen",
            "Shenzhen landmark",
        ],
        "keywords": [
            "shenzhen",
            "ping an",
            "civic center",
            "futian",
        ],
    },
    "\u5e7f\u5dde": {
        "queries": [
            "Canton Tower Guangzhou",
            "Pearl River Guangzhou",
            "Guangzhou skyline",
            "Guangzhou landmark",
        ],
        "keywords": [
            "guangzhou",
            "canton tower",
            "pear river",
            "pearl river",
        ],
    },
    "\u82cf\u5dde": {
        "queries": [
            "Humble Administrator's Garden Suzhou",
            "Suzhou ancient town",
            "Suzhou skyline",
            "Suzhou landmark",
        ],
        "keywords": [
            "suzhou",
            "humble administrator",
            "ancient town",
            "garden",
        ],
    },
    "\u5357\u4eac": {
        "queries": [
            "Confucius Temple Nanjing",
            "Xuanwu Lake Nanjing",
            "Nanjing skyline",
            "Nanjing landmark",
        ],
        "keywords": [
            "nanjing",
            "confucius temple",
            "xuanwu lake",
        ],
    },
}


def normalize_city(city: str) -> str:
    normalized_city = city.strip()
    if not normalized_city:
        return ""

    normalized_city = CITY_ALIASES.get(normalized_city, normalized_city)
    for suffix in ("\u5e02", "\u533a", "\u53bf", "\u7701", "\u7279\u522b\u884c\u653f\u533a"):
        if normalized_city.endswith(suffix) and len(normalized_city) > 2:
            normalized_city = normalized_city[: -len(suffix)]
            break
    return normalized_city.strip()


def get_curated_city_feature_image(city: str) -> CityFeatureImage | None:
    normalized_city = normalize_city(city)
    return CURATED_CITY_FEATURE_IMAGES.get(normalized_city)


def get_city_feature_search_config(city: str) -> dict[str, Any]:
    normalized_city = normalize_city(city)
    english_name = CITY_TRANSLATIONS.get(normalized_city, normalized_city)
    configured = CITY_FEATURE_IMAGE_SEARCH.get(normalized_city)
    if configured:
        return configured

    return {
        "queries": [
            f"{english_name} landmark",
            f"{english_name} skyline",
            f"{english_name} travel cityscape",
            english_name,
        ],
        "keywords": [english_name.lower(), "landmark", "skyline"],
    }
