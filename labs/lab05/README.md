# ЛР №5. Прикладні бібліотеки Python для аналізу даних та парсингу

Програма перетворює дві локальні HTML-сторінки на аналітичний звіт.

**Варіант 10:** енергоспоживання, добове спостереження будівлі.
x — кількість активних приладів, y — споживання (кВт·год). Відбір: `y >= 20`.

## Встановлення

З кореня репозиторію, в активованому `.venv` (Python 3.12+):

```bash
pip install beautifulsoup4 "numpy>=2,<3" "pandas>=2.2.2,<4" "scipy>=1.13,<2"
pip freeze | grep -i -E "beautifulsoup4|numpy|pandas|scipy"   # версії для requirements.txt
```

У `shared/student.py` має бути `VARIANT_NUMBER = 10`.

## Запуск

```bash
python -m labs.lab05.main --input-dir labs/lab05/data/variant_10 --output-dir labs/lab05/results/run_01
```

Каталог результатів має бути новим або порожнім (інакше запуск завершується з помилкою
без перезапису). Код завершення: `0` — успіх, `1` — помилка запуску чи обчислення.

## Вихідні файли

| Файл | Зміст |
|------|-------|
| `clean.csv` | очищені записи (без дублікатів); пропущений y — порожня комірка |
| `rejected.csv` | відхилені рядки з колонкою `reason` |
| `group_summary.csv` | rows, known_y, missing_y, mean_y, median_y, above_count по групах |
| `summary.json` | варіант, поріг, показники якості, NumPy-підсумок, кореляції Пірсона |

## Перевірка

```bash
python -m pytest labs/lab05/tests -q
ruff check labs/lab05
ruff format --check labs/lab05
```
