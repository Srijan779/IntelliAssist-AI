import json

from intelliassist.qa import answer_from_tables
from intelliassist.tables import format_result, parse_query, run_query, to_number

COLS = ["S. NO.", "STUDENT NAME", "ENTRY NO.", "PROGRAMME", "CLASSES ATTENDED", "ATTENDANCE (%)"]
ROWS = [
    ["1", "ABRAR ARSHID", "23BME002", "BTECH MECHANICAL", "11", "26.8"],
    ["2", "ABRAR ARSHID", "23BME003", "BTECH MECHANICAL", "1", "2.90%"],
    ["3", "ABRAR  ARSHID", "23BME005", "BTECH MECHANICAL", "1", "2.90%"],
    ["4", "DHRUV KHAJOORIA", "26BTBIO009", "BTECH BIOTECH", "NIL", "0"],
    ["5", "AASTIKA SHARMA", "22IBO001", "BSC BIOTECH", "12", "50"],
]
TABLES = [{"columns": COLS, "rows": [dict(zip(COLS, r)) for r in ROWS], "source": "list.pdf, pages 1-2"}]


def _q(**kw):
    base = {"applicable": True, "table": 0, "filters": [], "distinct_by": None,
            "operation": "count", "target_column": None, "group_by": None, "show_columns": []}
    base.update(kw)
    return base


def test_to_number_handles_percent_and_nil():
    assert to_number("2.90%") == 2.9 and to_number("NIL") == 0 and to_number("abc") is None


def test_count_unique_students_below_threshold():
    r = run_query(_q(filters=[{"column": "CLASSES ATTENDED", "op": "<", "value": 10}],
                     distinct_by="STUDENT NAME"), TABLES)
    assert r["matched_rows"] == 3   # two Abrar rows + Dhruv (NIL counts as 0)
    assert r["value"] == 2          # Abrar counted once (extra spaces ignored)
    assert "**2** found, counting each **STUDENT NAME** once (3 matching rows" in format_result(r)


def test_text_filter_group_and_average():
    r = run_query(_q(filters=[{"column": "programme", "op": "contains", "value": "mechanical"}]), TABLES)
    assert r["value"] == 3
    r = run_query(_q(operation="average", target_column="ATTENDANCE (%)", group_by="PROGRAMME"), TABLES)
    assert dict(r["groups"])["BSC BIOTECH"] == 50


def test_min_returns_the_matching_rows():
    r = run_query(_q(operation="min", target_column="CLASSES ATTENDED"), TABLES)
    assert r["value"] == 0 and r["rows"][0]["STUDENT NAME"] == "DHRUV KHAJOORIA"


def test_invalid_queries_are_rejected():
    assert run_query(_q(filters=[{"column": "NOPE", "op": "<", "value": 1}]), TABLES) is None
    assert run_query(_q(operation="delete"), TABLES) is None
    assert parse_query('{"applicable": false}') is None
    assert parse_query("not json") is None


def test_answer_from_tables_uses_llm_only_for_the_query():
    query = _q(filters=[{"column": "CLASSES ATTENDED", "op": "<", "value": 10}], distinct_by="ENTRY NO.")
    answer = answer_from_tables("how many entries attended < 10", "", TABLES, lambda prompt: json.dumps(query))
    assert answer.startswith("**3** found, counting each **ENTRY NO.** once")
    assert answer_from_tables("q", "", TABLES, lambda prompt: "⚠️ error") is None
