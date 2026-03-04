from __future__ import annotations

import sqlglot
from sqlglot import exp

from bq_sql_analyst.models import QuerySpec
from bq_sql_analyst.validation.safety import SafetyError


def assert_required_columns(sql: str, spec: QuerySpec) -> None:
    if not spec.required_columns:
        return

    parsed = sqlglot.parse_one(sql, dialect="bigquery")

    # Collect SELECT aliases + plain column names
    found: set[str] = set()

    select = parsed.args.get("expressions") or []
    for e in select:
        alias = e.alias
        if alias:
            found.add(alias.lower())

        # include column identifiers inside expression
        for c in e.find_all(exp.Column):
            found.add(c.name.lower())

    required = {c.name.lower() for c in spec.required_columns}
    missing = sorted(required - found)
    if missing:
        raise SafetyError(f"Missing required output columns: {', '.join(missing)}")


def assert_date_filter_present(sql: str, spec: QuerySpec) -> None:
    if not (spec.constraints.date_range_days and spec.constraints.date_column):
        return

    parsed = sqlglot.parse_one(sql, dialect="bigquery")
    where = parsed.args.get("where")
    if where is None:
        raise SafetyError("Missing WHERE clause required by date_range_days constraint.")

    if spec.constraints.date_column.lower() not in where.sql(dialect="bigquery").lower():
        raise SafetyError(
            f"WHERE clause must reference date_column '{spec.constraints.date_column}'."
        )
