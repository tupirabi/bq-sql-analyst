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


def assert_allowed_columns(sql: str, schema: SchemaSpec) -> None:
    parsed = sqlglot.parse_one(sql, dialect="bigquery")

    # Build lookup: table -> allowed columns
    table_columns = {
        table.name: {col.name for col in table.columns}
        for table in schema.tables
    }

    def _column_table_name(column: exp.Column) -> str | None:
        """Get full qualified table name from column (e.g. analytics.events)."""
        if not column.table:
            return None
        parts = []
        if column.args.get("catalog"):
            parts.append(column.text("catalog"))
        if column.args.get("db"):
            parts.append(column.text("db"))
        if column.args.get("table"):
            parts.append(column.text("table"))
        return ".".join(parts) if parts else (column.table or None)

    referenced_columns = [
        (_column_table_name(column), column.name)
        for column in parsed.find_all(exp.Column)
    ]

    errors = []

    for table_alias, col_name in referenced_columns:
        # If no explicit table qualifier, allow for now
        if not table_alias:
            continue

        if table_alias not in table_columns:
            errors.append(f"{table_alias}.{col_name}")
            continue

        if col_name not in table_columns[table_alias]:
            errors.append(f"{table_alias}.{col_name}")

    if errors:
        raise SafetyError(
            f"Query references unknown columns: {', '.join(errors)}"
        )