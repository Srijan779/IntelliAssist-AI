"""Exact answers over tables (counts, totals, averages, filtered lists).

Language models are unreliable at counting or de-duplicating long lists, so for
those questions the model only translates the question into a small JSON query
(filters, unique-by, operation). Python then computes the result exactly.
The query is plain data, never code, so nothing the model writes is executed.
"""
import json
import re

OPERATIONS = {"count", "list", "sum", "average", "min", "max"}
COMPARISONS = {"<", "<=", ">", ">=", "==", "!=", "contains", "not_contains"}
MAX_ROWS_SHOWN = 60       # for 'list' questions
PREVIEW_ROWS = 10         # other questions only preview the matching rows
_MISSING_AS_ZERO = {"NIL", "NILL", "ZERO"}


def _norm(value) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def to_number(value):
    text = str(value).strip().upper().replace(",", "")
    if text in _MISSING_AS_ZERO:
        return 0.0
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    return float(match.group()) if match else None


def _fmt(number) -> str:
    return f"{number:,.2f}".rstrip("0").rstrip(".") if isinstance(number, float) else str(number)


# ---------- prompt for the model ----------
def build_query_prompt(question: str, history: str, tables: list[dict]) -> str:
    described = []
    for i, t in enumerate(tables):
        sample = json.dumps(t["rows"][:3], ensure_ascii=False)
        described.append(
            f"Table {i} (from {t['source']}, {len(t['rows'])} rows)\n"
            f"Columns: {json.dumps(t['columns'], ensure_ascii=False)}\nSample rows: {sample}"
        )
    history_block = f"\nConversation so far (for follow-up questions):\n{history}\n" if history else ""
    return f"""You translate a question about tabular data into a JSON query. Do NOT answer the question.

{chr(10).join(described)}
{history_block}
Question: {question}

Return ONLY a JSON object with these keys:
- "applicable": true if the question can be answered by filtering/counting/summing ONE of the tables above, else false
- "table": table number
- "filters": list of {{"column": <exact column name>, "op": one of < <= > >= == != contains not_contains, "value": <number or text>}}
- "distinct_by": exact column name to count each person/item once, else null. Use it when the user asks for
  unique people/items, "students" rather than "rows/entries", or to treat duplicates as one. For people use the
  NAME column (the same person can have several IDs/rows); use an ID column only if the user asks about IDs.
- "operation": one of count, list, sum, average, min, max
- "target_column": exact column name for sum/average/min/max, else null
- "group_by": exact column name to break the result down by (e.g. "per programme"), else null
- "show_columns": 2-5 exact column names that best identify each matching row
Use numbers for numeric comparisons (e.g. "attended less than 10 classes" -> op "<", value 10).
"""


def parse_query(text: str):
    match = re.search(r"\{.*\}", text or "", re.S)
    if not match:
        return None
    try:
        query = json.loads(match.group())
    except json.JSONDecodeError:
        return None
    return query if isinstance(query, dict) and query.get("applicable") else None


# ---------- execution ----------
def _resolve(name, columns):
    if not name:
        return None
    if name in columns:
        return name
    wanted = _norm(name)
    for col in columns:
        if _norm(col) == wanted:
            return col
    return None


def _matches(cell, op, value) -> bool:
    if op in ("contains", "not_contains"):
        found = _norm(value) in _norm(cell)
        return found if op == "contains" else not found
    left, right = to_number(cell), to_number(value)
    if left is not None and right is not None and (op not in ("==", "!=") or re.fullmatch(r"[\d.,% -]+", str(value).strip())):
        return {"<": left < right, "<=": left <= right, ">": left > right, ">=": left >= right,
                "==": left == right, "!=": left != right}[op]
    if op in ("==", "!="):
        equal = _norm(cell) == _norm(value)
        return equal if op == "==" else not equal
    return False


def _aggregate(rows, operation, target):
    if operation in ("count", "list"):
        return len(rows)
    numbers = [n for n in (to_number(r.get(target, "")) for r in rows) if n is not None]
    if not numbers:
        return None
    return {"sum": sum(numbers), "average": sum(numbers) / len(numbers),
            "min": min(numbers), "max": max(numbers)}[operation]


def run_query(query: dict, tables: list[dict]):
    """Execute a validated query. Returns a result dict, or None if the query is invalid."""
    try:
        table = tables[int(query.get("table", 0))]
    except (ValueError, TypeError, IndexError):
        return None
    columns = table["columns"]
    operation = str(query.get("operation", "count")).lower()
    if operation not in OPERATIONS:
        return None

    rows = list(table["rows"])
    criteria, filter_columns = [], []
    for f in query.get("filters") or []:
        col, op = _resolve(f.get("column"), columns), str(f.get("op", "")).strip()
        if col is None or op not in COMPARISONS:
            return None
        rows = [r for r in rows if _matches(r.get(col, ""), op, f.get("value", ""))]
        criteria.append(f"{col} {op} {f.get('value')}")
        filter_columns.append(col)
    matched_rows = len(rows)

    distinct = _resolve(query.get("distinct_by"), columns)
    if query.get("distinct_by") and distinct is None:
        return None
    if distinct:
        seen, unique = set(), []
        for r in rows:
            key = _norm(r.get(distinct, ""))
            if key not in seen:
                seen.add(key)
                unique.append(r)
        rows = unique

    target = _resolve(query.get("target_column"), columns)
    if operation in ("sum", "average", "min", "max") and target is None:
        return None
    value = _aggregate(rows, operation, target)
    if operation in ("min", "max") and value is not None:
        rows = [r for r in rows if to_number(r.get(target, "")) == value]

    groups = None
    group_col = _resolve(query.get("group_by"), columns)
    if group_col:
        buckets = {}
        for r in rows:
            buckets.setdefault(" ".join(str(r.get(group_col, "")).split()) or "(blank)", []).append(r)
        groups = [(g, _aggregate(rs, operation, target)) for g, rs in buckets.items()]

    show = [c for c in (_resolve(c, columns) for c in query.get("show_columns") or []) if c]
    if not show:
        show = columns[:3]
    for extra in [distinct, target, *filter_columns]:
        if extra and extra not in show:
            show.append(extra)

    return {
        "operation": operation, "value": value, "rows": rows, "matched_rows": matched_rows,
        "criteria": criteria, "distinct_by": distinct, "target": target, "groups": groups,
        "group_by": group_col, "show_columns": show, "source": table["source"],
    }


# ---------- presentation ----------
def _md_cell(value) -> str:
    return " ".join(str(value).split()).replace("|", "/")


def format_result(result: dict) -> str:
    op, value, distinct = result["operation"], result["value"], result["distinct_by"]
    lines = []

    if value is None:
        lines.append("No numeric values were found for that calculation.")
    elif op in ("count", "list"):
        if distinct:
            lines.append(
                f"**{_fmt(value)}** found, counting each **{distinct}** once "
                f"({result['matched_rows']} matching rows in total)."
            )
        else:
            lines.append(f"**{_fmt(value)}** matching rows.")
    else:
        label = {"sum": "Total", "average": "Average", "min": "Lowest", "max": "Highest"}[op]
        lines.append(f"**{label} {result['target']}: {_fmt(value)}** (from {len(result['rows'])} rows).")

    if result["criteria"]:
        lines.append("Criteria: " + "; ".join(f"`{c}`" for c in result["criteria"]))

    if result["groups"]:
        lines += ["", f"| {result['group_by']} | {op} |", "|---|---|"]
        lines += [f"| {_md_cell(g)} | {_fmt(v) if v is not None else '-'} |" for g, v in result["groups"]]
    elif result["rows"] and op != "sum" and op != "average":
        cols = result["show_columns"]
        lines += ["", "| " + " | ".join(_md_cell(c) for c in cols) + " |", "|" + "---|" * len(cols)]
        limit = MAX_ROWS_SHOWN if op == "list" else PREVIEW_ROWS
        for r in result["rows"][:limit]:
            lines.append("| " + " | ".join(_md_cell(r.get(c, "")) for c in cols) + " |")
        if len(result["rows"]) > limit:
            hint = "" if op == "list" else " Ask me to list them to see more."
            lines.append(f"\n...and {len(result['rows']) - limit} more.{hint}")

    lines.append(f"\nSource: {result['source']} (computed exactly from the table; the AI only interpreted your question)")
    return "\n".join(lines)
