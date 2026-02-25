from __future__ import annotations

from typing import Callable

from bq_sql_analyst.models import SchemaSpec
from bq_sql_analyst.safety import (
    SafetyError,
    assert_allowed_columns,
    assert_allowed_tables,
    assert_safe,
    assert_valid_sql,
    ensure_limit,
)

MAX_RETRIES = 2


def validate_sql(sql: str, schema: SchemaSpec) -> None:
    sql = ensure_limit(sql)
    assert_safe(sql)
    assert_valid_sql(sql)
    assert_allowed_tables(sql, schema)
    assert_allowed_columns(sql, schema)


def repair_sql(
    initial_sql: str,
    schema: SchemaSpec,
    llm_generate: Callable[[str], str],
) -> str:
    sql = initial_sql

    for _ in range(MAX_RETRIES + 1):
        try:
            validate_sql(sql, schema)
            return ensure_limit(sql)
        except SafetyError as e:
            error_message = str(e)

            repair_prompt = f"""
The following BigQuery SQL is invalid:

{sql}

Validation error:
{error_message}

Fix the query.
Return ONLY corrected BigQuery SQL.
"""

            sql = llm_generate(repair_prompt)

    raise SafetyError("SQL repair failed after max retries.")