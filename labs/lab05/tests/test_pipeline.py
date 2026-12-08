import json
import math
from pathlib import Path

import pandas as pd
import pytest

from labs.lab05 import main as cli
from labs.lab05.analysis import (
    CalculationError,
    build_summary,
    clean_data,
    numpy_summary,
    parse_number,
    pearson_result,
    summarize_groups,
)
from labs.lab05.parsing import PageStructureError, parse_page

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "variant_10"
THRESHOLD = 20

CARD = """<article class="measurement featured" data-id="{id}">
  <h2>Observation <span>1</span></h2>
  <time datetime="{date}">Date: {date}</time>
  <span class="group"> {group} </span>
  <span class="x"> {x} </span>
  <span class="y"> {y} </span>
</article>"""


def page(*cards: str, outside: str = "") -> str:
    body = "\n".join(cards)
    return (
        "<html><body>"
        f'<aside><span class="y">999999</span></aside>{outside}'
        f'<main id="measurements">{body}</main></body></html>'
    )


def card(id="A-1", date="2026-10-19", group="group-1", x="1", y="10,5"):
    return CARD.format(id=id, date=date, group=group, x=x, y=y)


def raw_frame(rows):
    """rows: (record_id, date, group, x, y) -> первинна таблиця."""
    records = [
        {
            "source_file": "page_1.html",
            "card_index": i,
            "record_id": r[0],
            "observed_at": r[1],
            "group": r[2],
            "x": r[3],
            "y": r[4],
        }
        for i, r in enumerate(rows, start=1)
    ]
    return pd.DataFrame(records)


# --- розбір HTML ---


def test_parse_page_reads_card_inside_container():
    records = parse_page(page(card()), "page_1.html")
    assert records == [
        {
            "source_file": "page_1.html",
            "card_index": 1,
            "record_id": "A-1",
            "observed_at": "2026-10-19",
            "group": "group-1",
            "x": "1",
            "y": "10,5",
        }
    ]


def test_parse_page_skips_elements_outside_container():
    outside = card(id="OUT-1") + '<span class="y">888</span>'
    records = parse_page(page(card(), outside=outside), "page_2.html")
    assert [r["record_id"] for r in records] == ["A-1"]


def test_parse_page_missing_fields_become_empty_strings():
    html = page('<article class="measurement"><span class="x">5</span></article>')
    record = parse_page(html, "page_1.html")[0]
    assert record["record_id"] == ""
    assert record["observed_at"] == ""
    assert record["group"] == ""
    assert record["y"] == ""
    assert record["x"] == "5"


@pytest.mark.parametrize(
    "html",
    ["<html><body></body></html>", '<main id="measurements"></main>', page()],
)
def test_parse_page_bad_structure(html):
    with pytest.raises(PageStructureError):
        parse_page(html, "page_1.html")


def test_parse_real_pages_have_20_cards_each():
    for name in ("page_1.html", "page_2.html"):
        html = (DATA_DIR / name).read_text(encoding="utf-8")
        assert len(parse_page(html, name)) == 20


# --- очищення ---


@pytest.mark.parametrize(
    ("text", "expected"),
    [("12,5", 12.5), (" 12.5 ", 12.5), ("0", 0.0), ("100", 100.0)],
)
def test_parse_number_valid(text, expected):
    assert parse_number(text) == expected


@pytest.mark.parametrize(
    "text", ["abc", "", "-1", "nan", "inf", "-inf", "1,000.5", "1_0", "—"]
)
def test_parse_number_invalid(text):
    with pytest.raises(ValueError):
        parse_number(text)


def test_decimal_comma_is_converted():
    result = clean_data(raw_frame([("A", "2026-10-19", "group-1", "1,5", "10,25")]))
    assert result.clean["x"].tolist() == [1.5]
    assert result.clean["y"].tolist() == [10.25]


def test_missing_y_is_kept_and_bad_y_rejected():
    raw = raw_frame(
        [
            ("A", "2026-10-19", "group-1", "1", ""),
            ("B", "2026-10-19", "group-1", "2", "—"),
            ("C", "2026-10-19", "group-1", "3", "0"),
            ("D", "2026-10-19", "group-1", "4", "abc"),
        ]
    )
    result = clean_data(raw)
    assert result.clean["record_id"].tolist() == ["A", "B", "C"]
    assert result.clean["y"].isna().tolist() == [True, True, False]
    assert result.clean["y"].iloc[2] == 0.0  # нуль — відоме значення
    assert result.rejected["record_id"].tolist() == ["D"]
    assert "y" in result.rejected["reason"].iloc[0]
    assert result.quality["missing_y_count"] == 2


@pytest.mark.parametrize(
    ("row", "fragment"),
    [
        (("", "2026-10-19", "group-1", "1", "1"), "record_id"),
        (("  ", "2026-10-19", "group-1", "1", "1"), "record_id"),
        (("A", "2026-02-30", "group-1", "1", "1"), "дата"),
        (("A", "2026-1-5", "group-1", "1", "1"), "дата"),
        (("A", "", "group-1", "1", "1"), "дата"),
        (("A", "2026-10-19", "group-5", "1", "1"), "група"),
        (("A", "2026-10-19", "", "1", "1"), "група"),
        (("A", "2026-10-19", "group-1", "-1", "1"), "x"),
        (("A", "2026-10-19", "group-1", "", "1"), "x"),
        (("A", "2026-10-19", "group-1", "1", "-5"), "y"),
        (("A", "2026-10-19", "group-1", "1", "inf"), "y"),
    ],
)
def test_invalid_rows_are_rejected_with_reason(row, fragment):
    result = clean_data(raw_frame([row, ("OK", "2026-10-19", "group-1", "1", "1")]))
    assert result.clean["record_id"].tolist() == ["OK"]
    assert len(result.rejected) == 1
    assert fragment in result.rejected["reason"].iloc[0]
    assert result.quality["rejected_count"] == 1


def test_duplicates_keep_first_valid_and_are_counted():
    raw = raw_frame(
        [
            ("A", "2026-10-19", "group-1", "1", "5"),
            ("B", "2026-10-19", "group-2", "2", "6"),
            ("A", "2026-10-20", "group-3", "3", "7"),
            ("B", "bad-date", "group-2", "4", "8"),
        ]
    )
    result = clean_data(raw)
    assert result.clean["record_id"].tolist() == ["A", "B"]
    assert result.clean["x"].tolist() == [1.0, 2.0]  # перша поява
    assert result.quality == {
        "raw_count": 4,
        "rejected_count": 1,
        "duplicate_count": 1,
        "clean_count": 2,
        "missing_y_count": 0,
    }


def test_invalid_first_occurrence_does_not_block_later_valid_one():
    raw = raw_frame(
        [
            ("A", "bad", "group-1", "1", "5"),
            ("A", "2026-10-19", "group-1", "2", "6"),
        ]
    )
    result = clean_data(raw)
    assert result.clean["x"].tolist() == [2.0]
    assert result.quality["duplicate_count"] == 0


# --- контрольний приклад розділу 6.2 ---


@pytest.fixture
def control_clean():
    raw = raw_frame(
        [
            ("C1", "2026-10-19", "group-1", "1", "10"),
            ("C2", "2026-10-19", "group-1", "2", ""),
            ("C3", "2026-10-19", "group-1", "3", "30"),
        ]
    )
    return clean_data(raw)


def test_control_example_group_summary(control_clean):
    summary = summarize_groups(control_clean.clean, 30)
    assert summary.to_dict("records") == [
        {
            "group": "group-1",
            "rows": 3,
            "known_y": 2,
            "missing_y": 1,
            "mean_y": 20.0,
            "median_y": 20.0,
            "above_count": 1,
        }
    ]


def test_control_example_numpy_and_correlation(control_clean):
    result = build_summary(control_clean.clean, control_clean.quality, 1, 30)
    assert result == {
        "variant": 1,
        "threshold": 30,
        "quality": {
            "raw_count": 3,
            "rejected_count": 0,
            "duplicate_count": 0,
            "clean_count": 3,
            "missing_y_count": 1,
        },
        "numpy_summary": {"mean_y": 20.0, "std_y": 10.0},
        "correlation": {
            "overall": {"pairs": 2, "r": None, "status": "insufficient_data"},
            "by_group": {
                "group-1": {"pairs": 2, "r": None, "status": "insufficient_data"}
            },
        },
    }


def test_threshold_boundary_is_inclusive():
    clean = clean_data(
        raw_frame(
            [
                ("A", "2026-10-19", "group-1", "1", "19,99"),
                ("B", "2026-10-19", "group-1", "2", "20"),
                ("C", "2026-10-19", "group-1", "3", "20,01"),
            ]
        )
    ).clean
    assert summarize_groups(clean, 20)["above_count"].tolist() == [2]


def test_group_without_known_y():
    clean = clean_data(raw_frame([("A", "2026-10-19", "group-2", "1", "")])).clean
    row = summarize_groups(clean, 20).iloc[0]
    assert row["known_y"] == 0
    assert row["missing_y"] == 1
    assert pd.isna(row["mean_y"])
    assert pd.isna(row["median_y"])
    assert row["above_count"] == 0


def test_numpy_summary_all_missing_is_none():
    clean = clean_data(raw_frame([("A", "2026-10-19", "group-2", "1", "")])).clean
    assert numpy_summary(clean) == {"mean_y": None, "std_y": None}


# --- кореляція ---


def test_pearson_perfect_negative():
    result = pearson_result(pd.Series([1.0, 2.0, 3.0]), pd.Series([3.0, 2.0, 1.0]))
    assert result["status"] == "ok"
    assert result["pairs"] == 3
    assert result["r"] == pytest.approx(-1.0)


def test_pearson_uses_complete_pairs_only():
    x = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    y = pd.Series([2.0, math.nan, 6.0, 8.0, 10.0])
    result = pearson_result(x, y)
    assert result["pairs"] == 4
    assert result["r"] == pytest.approx(1.0)


def test_pearson_constant_input():
    constant_x = pearson_result(pd.Series([5.0] * 4), pd.Series([1.0, 2.0, 3.0, 4.0]))
    constant_y = pearson_result(pd.Series([1.0, 2.0, 3.0, 4.0]), pd.Series([7.0] * 4))
    assert constant_x == {"pairs": 4, "r": None, "status": "constant_input"}
    assert constant_y == {"pairs": 4, "r": None, "status": "constant_input"}


def test_pearson_checks_pair_count_before_constancy():
    result = pearson_result(pd.Series([1.0, 1.0]), pd.Series([2.0, 3.0]))
    assert result["status"] == "insufficient_data"


def test_calculation_error_on_non_finite_values():
    clean = pd.DataFrame({"y": [1.0, math.inf]})
    with pytest.raises(CalculationError):
        numpy_summary(clean)


# --- повний запуск на даних варіанта 10 ---


@pytest.fixture
def full_run(tmp_path):
    out = tmp_path / "run"
    cli.run(DATA_DIR, out, 10, THRESHOLD)
    return out


def test_full_run_creates_four_files(full_run):
    names = sorted(p.name for p in full_run.iterdir())
    assert names == ["clean.csv", "group_summary.csv", "rejected.csv", "summary.json"]


def test_full_run_quality_counts(full_run):
    summary = json.loads((full_run / "summary.json").read_text(encoding="utf-8"))
    assert summary["variant"] == 10
    assert summary["threshold"] == 20
    assert summary["quality"] == {
        "raw_count": 40,
        "rejected_count": 4,
        "duplicate_count": 2,
        "clean_count": 34,
        "missing_y_count": 2,
    }
    assert summary["correlation"]["overall"]["pairs"] == 32
    assert summary["correlation"]["overall"]["status"] == "ok"
    group4 = summary["correlation"]["by_group"]["group-4"]
    assert group4 == {"pairs": 8, "r": None, "status": "constant_input"}


def test_full_run_group_counts(full_run):
    table = pd.read_csv(full_run / "group_summary.csv")
    assert table["group"].tolist() == ["group-1", "group-2", "group-3", "group-4"]
    assert table["rows"].tolist() == [9, 9, 8, 8]
    assert table["known_y"].tolist() == [8, 8, 8, 8]
    assert table["missing_y"].tolist() == [1, 1, 0, 0]


def test_full_run_csv_formats(full_run):
    clean = pd.read_csv(full_run / "clean.csv")
    assert clean["observed_at"].str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()
    assert clean["record_id"].is_unique
    assert clean["y"].isna().sum() == 2  # порожні комірки, не нулі
    rejected = pd.read_csv(full_run / "rejected.csv")
    assert len(rejected) == 4
    assert rejected["reason"].notna().all()


def test_empty_rejected_file_keeps_header(tmp_path):
    raw = raw_frame([("A", "2026-10-19", "group-1", "1", "1")])
    result = clean_data(raw)
    path = tmp_path / "rejected.csv"
    result.rejected.to_csv(path, index=False, encoding="utf-8")
    header = path.read_text(encoding="utf-8").splitlines()[0]
    assert header == "source_file,card_index,record_id,observed_at,group,x,y,reason"


# --- CLI та помилки запуску ---


def run_cli(capsys, *args):
    code = cli.main(list(args))
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def make_input(tmp_path, page_1, page_2=None):
    directory = tmp_path / "in"
    directory.mkdir()
    (directory / "page_1.html").write_text(page_1, encoding="utf-8")
    (directory / "page_2.html").write_text(page_2 or page_1, encoding="utf-8")
    return directory


def test_cli_success(tmp_path, capsys):
    out = tmp_path / "out"
    code, stdout, stderr = run_cli(
        capsys, "--input-dir", str(DATA_DIR), "--output-dir", str(out)
    )
    assert code == 0
    assert "Готово" in stdout
    assert stderr == ""
    assert (out / "summary.json").exists()


def test_cli_refuses_non_empty_output_dir(tmp_path, capsys):
    out = tmp_path / "out"
    out.mkdir()
    (out / "old.txt").write_text("keep", encoding="utf-8")
    code, stdout, stderr = run_cli(
        capsys, "--input-dir", str(DATA_DIR), "--output-dir", str(out)
    )
    assert code == 1
    assert "непорожній" in stderr
    assert stdout == ""
    assert [p.name for p in out.iterdir()] == ["old.txt"]


def test_cli_missing_input_file(tmp_path, capsys):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = tmp_path / "out"
    code, _, stderr = run_cli(
        capsys, "--input-dir", str(empty), "--output-dir", str(out)
    )
    assert code == 1
    assert "page_1.html" in stderr
    assert not out.exists()  # нічого не записано


def test_cli_invalid_utf8(tmp_path, capsys):
    directory = tmp_path / "in"
    directory.mkdir()
    (directory / "page_1.html").write_bytes(b"\xff\xfe\x00bad")
    (directory / "page_2.html").write_text("x", encoding="utf-8")
    code, _, stderr = run_cli(
        capsys, "--input-dir", str(directory), "--output-dir", str(tmp_path / "o")
    )
    assert code == 1
    assert "UTF-8" in stderr


def test_cli_bad_page_structure(tmp_path, capsys):
    directory = make_input(tmp_path, "<html><body>nothing</body></html>")
    out = tmp_path / "out"
    code, _, stderr = run_cli(
        capsys, "--input-dir", str(directory), "--output-dir", str(out)
    )
    assert code == 1
    assert "структура сторінки" in stderr
    assert not out.exists()


def test_cli_no_clean_rows(tmp_path, capsys):
    directory = make_input(tmp_path, page(card(id="", y="1")))
    out = tmp_path / "out"
    code, _, stderr = run_cli(
        capsys, "--input-dir", str(directory), "--output-dir", str(out)
    )
    assert code == 1
    assert "придатних" in stderr
    assert not out.exists()


def test_cli_all_y_missing_still_succeeds(tmp_path, capsys):
    directory = make_input(
        tmp_path, page(card(id="A", y="—"), card(id="B", x="2", y=""))
    )
    out = tmp_path / "out"
    code, _, _ = run_cli(
        capsys, "--input-dir", str(directory), "--output-dir", str(out)
    )
    assert code == 0
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert summary["numpy_summary"] == {"mean_y": None, "std_y": None}
    assert summary["correlation"]["overall"]["status"] == "insufficient_data"


def test_cli_write_failure_reports_incomplete(tmp_path, capsys, monkeypatch):
    def boom(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(pd.DataFrame, "to_csv", boom)
    out = tmp_path / "out"
    code, _, stderr = run_cli(
        capsys, "--input-dir", str(DATA_DIR), "--output-dir", str(out)
    )
    assert code == 1
    assert "неповний" in stderr
    assert "Готово" not in stderr


def test_cli_unsupported_variant(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cli, "VARIANT_NUMBER", 3)
    code, _, stderr = run_cli(
        capsys, "--input-dir", str(DATA_DIR), "--output-dir", str(tmp_path / "o")
    )
    assert code == 1
    assert "не реалізовано" in stderr


def test_cli_missing_arguments_exit_2(capsys):
    with pytest.raises(SystemExit) as info:
        cli.main([])
    assert info.value.code == 2
