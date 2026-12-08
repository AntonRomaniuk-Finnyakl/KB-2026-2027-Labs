"""Очищення, групові зведення та числові обчислення."""

import datetime
import math
import re
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from labs.lab05.parsing import RAW_COLUMNS

GROUPS = frozenset({"group-1", "group-2", "group-3", "group-4"})
MISSING_MARKERS = frozenset({"", "—"})
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
MIN_PAIRS = 3


class CalculationError(ValueError):
    """Обчислення дало невизначений або нескінченний результат."""


@dataclass
class CleaningResult:
    """Результат очищення: чиста таблиця, відхилені рядки та показники якості."""

    clean: pd.DataFrame
    rejected: pd.DataFrame
    quality: dict[str, int]


def parse_number(text: str) -> float:
    """Перетворити текст на скінченне невід'ємне число (кома або крапка)."""
    cleaned = text.strip().replace(",", ".")
    if not cleaned or "_" in cleaned:
        raise ValueError("некоректний числовий текст")
    try:
        value = float(cleaned)
    except ValueError:
        raise ValueError("некоректний числовий текст") from None
    if not math.isfinite(value):
        raise ValueError("нескінченність або NaN")
    if value < 0:
        raise ValueError("від'ємне число")
    return value


def _parse_date(text: str) -> datetime.date | None:
    if DATE_PATTERN.fullmatch(text) is None:
        return None
    try:
        return datetime.date.fromisoformat(text)
    except ValueError:
        return None


def _validate_row(row: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
    """Повернути (розібраний рядок, "") або (None, причина відхилення)."""
    record_id = str(row["record_id"]).strip()
    if not record_id:
        return None, "порожній record_id"
    observed_at = _parse_date(str(row["observed_at"]))
    if observed_at is None:
        return None, "некоректна дата observed_at (потрібен YYYY-MM-DD)"
    group = str(row["group"]).strip()
    if group not in GROUPS:
        return None, "невідома група"
    try:
        x_value = parse_number(str(row["x"]))
    except ValueError as exc:
        return None, f"некоректне значення x: {exc}"
    y_text = str(row["y"]).strip()
    y_value = math.nan
    if y_text not in MISSING_MARKERS:
        try:
            y_value = parse_number(y_text)
        except ValueError as exc:
            return None, f"некоректне значення y: {exc}"
    parsed = {
        "source_file": row["source_file"],
        "card_index": row["card_index"],
        "record_id": record_id,
        "observed_at": observed_at,
        "group": group,
        "x": x_value,
        "y": y_value,
    }
    return parsed, ""


def clean_data(raw: pd.DataFrame) -> CleaningResult:
    """Застосувати правила очищення розділу 3.3 до первинної таблиці."""
    valid: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for row in raw.to_dict("records"):
        parsed, reason = _validate_row(row)
        if parsed is None:
            rejected.append({**row, "reason": reason})
        else:
            valid.append(parsed)
    valid_frame = pd.DataFrame(valid, columns=RAW_COLUMNS)
    clean = valid_frame.drop_duplicates(subset="record_id", keep="first")
    clean = clean.reset_index(drop=True)
    rejected_frame = pd.DataFrame(rejected, columns=[*RAW_COLUMNS, "reason"])
    quality = {
        "raw_count": len(raw),
        "rejected_count": len(rejected_frame),
        "duplicate_count": len(valid_frame) - len(clean),
        "clean_count": len(clean),
        "missing_y_count": int(clean["y"].isna().sum()),
    }
    balance = (
        quality["rejected_count"] + quality["duplicate_count"] + quality["clean_count"]
    )
    if quality["raw_count"] != balance:
        raise CalculationError("порушено баланс кількостей після очищення")
    return CleaningResult(clean, rejected_frame, quality)


def summarize_groups(clean: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """Зведення по групах; невідомі y не враховуються у середніх і порозі."""
    columns = [
        "group",
        "rows",
        "known_y",
        "missing_y",
        "mean_y",
        "median_y",
        "above_count",
    ]
    rows = []
    for group, part in clean.groupby("group", sort=True):
        known = part["y"].dropna()
        rows.append(
            {
                "group": group,
                "rows": len(part),
                "known_y": len(known),
                "missing_y": len(part) - len(known),
                "mean_y": float(known.mean()) if len(known) else None,
                "median_y": float(known.median()) if len(known) else None,
                "above_count": int((known >= threshold).sum()),
            }
        )
    return pd.DataFrame(rows, columns=columns)


def numpy_summary(clean: pd.DataFrame) -> dict[str, float | None]:
    """Середнє та стандартне відхилення (ddof=0) відомих y усього набору."""
    values = clean["y"].dropna().to_numpy(dtype=float)
    if values.size == 0:
        return {"mean_y": None, "std_y": None}
    if not np.isfinite(values).all():
        raise CalculationError("значення y містять нескінченність або NaN")
    mean = float(np.mean(values))
    std = float(np.std(values, ddof=0))
    if not (math.isfinite(mean) and math.isfinite(std)):
        raise CalculationError("середнє або стандартне відхилення не є скінченним")
    return {"mean_y": mean, "std_y": std}


def pearson_result(x: pd.Series, y: pd.Series) -> dict[str, Any]:
    """Кореляція Пірсона за повними парами: {pairs, r, status}."""
    mask = x.notna() & y.notna()
    xs = x[mask].to_numpy(dtype=float)
    ys = y[mask].to_numpy(dtype=float)
    pairs = int(xs.size)
    if pairs < MIN_PAIRS:
        return {"pairs": pairs, "r": None, "status": "insufficient_data"}
    if np.all(xs == xs[0]) or np.all(ys == ys[0]):
        return {"pairs": pairs, "r": None, "status": "constant_input"}
    r = float(stats.pearsonr(xs, ys).statistic)
    if not math.isfinite(r):
        raise CalculationError("коефіцієнт кореляції не є скінченним")
    return {"pairs": pairs, "r": r, "status": "ok"}


def build_summary(
    clean: pd.DataFrame, quality: dict[str, int], variant: int, threshold: float
) -> dict[str, Any]:
    """Скласти структуру summary.json (лише типи Python)."""
    by_group = {
        str(group): pearson_result(part["x"], part["y"])
        for group, part in clean.groupby("group", sort=True)
    }
    return {
        "variant": variant,
        "threshold": threshold,
        "quality": quality,
        "numpy_summary": numpy_summary(clean),
        "correlation": {
            "overall": pearson_result(clean["x"], clean["y"]),
            "by_group": by_group,
        },
    }
