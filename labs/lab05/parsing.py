"""Розбір HTML-сторінки на первинні записи (без читання файлів і аналізу)."""

from typing import Any

from bs4 import BeautifulSoup
from bs4.element import Tag

CARD_SELECTOR = "main#measurements article.measurement"
RAW_COLUMNS = [
    "source_file",
    "card_index",
    "record_id",
    "observed_at",
    "group",
    "x",
    "y",
]


class PageStructureError(ValueError):
    """Структура сторінки не відповідає очікуваній (немає контейнера чи карток)."""


def _text(card: Tag, selector: str) -> str:
    """Текст елемента всередині картки або порожній рядок, якщо його немає."""
    element = card.select_one(selector)
    if element is None:
        return ""
    return element.get_text(" ", strip=True)


def _attr(card: Tag, selector: str, name: str) -> str:
    """Значення атрибута елемента всередині картки або порожній рядок."""
    element = card.select_one(selector)
    if element is None:
        return ""
    value = element.get(name)
    return value.strip() if isinstance(value, str) else ""


def parse_page(html: str, source_file: str) -> list[dict[str, Any]]:
    """Перетворити HTML сторінки на список первинних записів.

    Береться лише article.measurement усередині main#measurements. Поля
    збираються в межах однієї картки; відсутнє поле дає порожній рядок.
    x та y залишаються рядками. Без контейнера чи карток — PageStructureError.
    """
    soup = BeautifulSoup(html, "html.parser")
    if soup.select_one("main#measurements") is None:
        raise PageStructureError(f"{source_file}: немає контейнера main#measurements")
    cards = soup.select(CARD_SELECTOR)
    if not cards:
        raise PageStructureError(f"{source_file}: у контейнері немає карток")
    records = []
    for index, card in enumerate(cards, start=1):
        data_id = card.get("data-id")
        records.append(
            {
                "source_file": source_file,
                "card_index": index,
                "record_id": data_id.strip() if isinstance(data_id, str) else "",
                "observed_at": _attr(card, "time", "datetime"),
                "group": _text(card, ".group"),
                "x": _text(card, ".x"),
                "y": _text(card, ".y"),
            }
        )
    return records
