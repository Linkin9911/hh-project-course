from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import cast

import requests

BASE_URL = "https://api.hh.ru"


def get_employer_by_id(employer_id: int) -> Optional[Dict[str, Any]]:
    """Получает данные об одном работодателе по ID."""
    response = requests.get(f"{BASE_URL}/employers/{employer_id}")
    if response.status_code == 200:
        data = response.json()
        # Явно говорим mypy: результат — это Dict[str, Any] или None
        return cast(Optional[Dict[str, Any]], data)
    return None


def get_vacancies_by_employer(employer_id: int) -> List[Dict[str, Any]]:
    """Получает список вакансий конкретного работодателя."""
    vacancies: List[Dict[str, Any]] = []
    page = 0
    per_page = 100

    while True:
        response = requests.get(
            f"{BASE_URL}/vacancies",
            params={"employer_id": employer_id, "page": page, "per_page": per_page},
        )
        if response.status_code != 200:
            break

        data = response.json()
        items = data.get("items", [])
        if not items:
            break

        # Приводим к нужному типу, чтобы mypy был спокоен
        vacancies.extend(cast(List[Dict[str, Any]], items))

        total_pages = data.get("pages", 0)
        if page >= total_pages - 1:
            break
        page += 1

    return vacancies


def get_top_employers(limit: int = 20) -> List[Dict[str, Any]]:
    """Получает топ работодателей (для выбора 10 компаний)."""
    response = requests.get(f"{BASE_URL}/employers", params={"per_page": limit})
    if response.status_code == 200:
        data = response.json()
        items = data.get("items", [])
        # Гарантированно говорим mypy, что items — это список словарей
        return cast(List[Dict[str, Any]], items)
    return []
