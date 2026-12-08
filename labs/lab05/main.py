"""Аналітичний звіт за двома HTML-сторінками (ЛР №5, варіант 10)."""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from labs.lab05.analysis import (
    CalculationError,
    build_summary,
    clean_data,
    summarize_groups,
)
from labs.lab05.parsing import PageStructureError, parse_page
from shared.student import VARIANT_NUMBER

PAGE_NAMES = ("page_1.html", "page_2.html")
# Налаштування реалізованого варіанта: y >= threshold (споживання, кВт·год).
VARIANT_SETTINGS = {10: {"threshold": 20}}


class RunError(Exception):
    """Помилка запуску з повідомленням для користувача."""


def build_parser() -> argparse.ArgumentParser:
    """Створити парсер аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        prog="labs.lab05.main", description="Аналіз двох HTML-сторінок (ЛР №5)."
    )
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser


def read_pages(input_dir: Path) -> pd.DataFrame:
    """Прочитати page_1.html і page_2.html (UTF-8) і зібрати первинну таблицю."""
    records = []
    for name in PAGE_NAMES:
        path = input_dir / name
        try:
            html = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise RunError(f"файл не знайдено: {path}") from None
        except UnicodeDecodeError:
            raise RunError(f"файл не є коректним UTF-8: {path}") from None
        except OSError:
            raise RunError(f"не вдалося прочитати файл: {path}") from None
        try:
            records.extend(parse_page(html, name))
        except PageStructureError as exc:
            raise RunError(f"неправильна структура сторінки: {exc}") from None
    return pd.DataFrame(records)


def check_output_dir(output_dir: Path) -> None:
    """Перевірити, що каталог результатів відсутній або порожній."""
    if output_dir.exists():
        if not output_dir.is_dir():
            raise RunError(f"{output_dir} не є каталогом")
        if any(output_dir.iterdir()):
            raise RunError(
                f"каталог результатів непорожній, перезапис заборонено: {output_dir}"
            )


def run(input_dir: Path, output_dir: Path, variant: int, threshold: float) -> None:
    """Прочитати, проаналізувати й лише потім записати чотири вихідні файли."""
    check_output_dir(output_dir)
    raw = read_pages(input_dir)
    result = clean_data(raw)
    if result.clean.empty:
        raise RunError("після очищення не залишилося придатних рядків")
    group_summary = summarize_groups(result.clean, threshold)
    summary = build_summary(result.clean, result.quality, variant, threshold)
    summary_text = json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False)

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        result.clean.to_csv(output_dir / "clean.csv", index=False, encoding="utf-8")
        result.rejected.to_csv(
            output_dir / "rejected.csv", index=False, encoding="utf-8"
        )
        group_summary.to_csv(
            output_dir / "group_summary.csv", index=False, encoding="utf-8"
        )
        (output_dir / "summary.json").write_text(summary_text + "\n", encoding="utf-8")
    except OSError:
        raise RunError(
            f"не вдалося записати результати, результат неповний: {output_dir}"
        ) from None


def main(argv: list[str] | None = None) -> int:
    """Запустити програму; повертає код завершення (0 — успіх, 1 — помилка)."""
    args = build_parser().parse_args(argv)
    settings = VARIANT_SETTINGS.get(VARIANT_NUMBER)
    if settings is None:
        print(f"Помилка: варіант {VARIANT_NUMBER} не реалізовано.", file=sys.stderr)
        return 1
    try:
        run(args.input_dir, args.output_dir, VARIANT_NUMBER, settings["threshold"])
    except RunError as exc:
        print(f"Помилка: {exc}.", file=sys.stderr)
        return 1
    except CalculationError as exc:
        print(f"Помилка обчислення: {exc}.", file=sys.stderr)
        return 1
    print(f"Готово: результати збережено в {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
