from __future__ import annotations

import sqlglot
from sqlglot.errors import ParseError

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