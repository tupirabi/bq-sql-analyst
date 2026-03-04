"""SQL AST extraction for evaluation."""

from __future__ import annotations

import sqlglot
from sqlglot import exp


def extract_tables(sql: str) -> set[str]:
    parsed = sqlglot.parse_one(sql, dialect="bigquery")
    return {t.sql(dialect="bigquery") for t in parsed.find_all(exp.Table)}


def extract_columns(sql: str) -> set[str]:
    parsed = sqlglot.parse_one(sql, dialect="bigquery")
    # Use named_selects for output column names (includes aliases like COUNT(*) AS user_count)
    columns = set()
    for select in parsed.find_all(exp.Select):
        columns.update(select.named_selects or [])
    return columns


def has_limit(sql: str) -> bool:
    parsed = sqlglot.parse_one(sql, dialect="bigquery")
    return parsed.find(exp.Limit) is not None
