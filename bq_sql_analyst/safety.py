from __future__ import annotations

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError
from bq_sql_analyst.models import SchemaSpec

FORBIDDEN_KEYWORDS = [
    "DELETE",
    "UPDATE",
    "MERGE",
    "CREATE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "INSERT",
]


class SafetyError(ValueError):
    pass


def assert_safe(sql: str) -> None:
    upper_sql = sql.upper()

    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in upper_sql:
            raise SafetyError(f"Forbidden keyword detected: {keyword}")


def ensure_limit(sql: str, default_limit: int = 1000) -> str:
    if "LIMIT" in sql.upper():
        return sql.strip()

    sql = sql.strip().rstrip(";")
    return f"{sql}\nLIMIT {default_limit}"


def assert_valid_sql(sql: str) -> None:
    try:
        sqlglot.parse_one(sql, dialect="bigquery")
    except ParseError as e:
        raise SafetyError(f"Invalid BigQuery SQL: {e}") from e


def assert_allowed_tables(sql: str, schema: SchemaSpec) -> None:
    parsed = sqlglot.parse_one(sql, dialect="bigquery")

    referenced_tables = {
        table.sql(dialect="bigquery")
        for table in parsed.find_all(exp.Table)
    }

    allowed_tables = {t.name for t in schema.tables}

    unknown_tables = referenced_tables - allowed_tables

    if unknown_tables:
        raise SafetyError(
            f"Query references unknown tables: {', '.join(unknown_tables)}"
        )