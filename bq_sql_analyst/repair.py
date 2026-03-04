from __future__ import annotations

from typing import Callable, Optional

from bq_sql_analyst.models import SchemaSpec
from bq_sql_analyst.safety import (
    SafetyError,
    assert_allowed_columns,
    assert_allowed_tables,
    assert_safe,
    assert_valid_sql,
    ensure_limit,
)
from bq_sql_analyst.spec import QuerySpec
from bq_sql_analyst.spec_validate import (
    assert_date_filter_present,
    assert_required_columns,
)

MAX_RETRIES = 2


def validate_sql(
    sql: str,
    schema: SchemaSpec,
    spec: Optional[QuerySpec] = None,
) -> None:
    default_limit = spec.constraints.default_limit if spec else 1000
    sql = ensure_limit(sql, default_limit=default_limit)

    assert_safe(sql)
    assert_valid_sql(sql)
    assert_allowed_tables(sql, schema)
    assert_allowed_columns(sql, schema)

    if spec is not None:
        assert_required_columns(sql, spec)
        assert_date_filter_present(sql, spec)


def repair_sql(
    initial_sql: str,
    schema: SchemaSpec,
    llm_generate: Callable[[str], str],
    spec: Optional[QuerySpec] = None,
) -> str:
    sql = initial_sql

    for _ in range(MAX_RETRIES + 1):
        try:
            validate_sql(sql, schema, spec=spec)
            default_limit = spec.constraints.default_limit if spec else 1000
            return ensure_limit(sql, default_limit=default_limit)

        except SafetyError as e:
            error_message = str(e)

            spec_block = ""
            if spec is not None:
                required_cols = [c.name for c in spec.required_columns]
                spec_block = (
                    f"\nRequired output columns: {required_cols}\n"
                    f"Constraints: {spec.constraints.model_dump()}\n"
                )

            repair_prompt = f"""
The following BigQuery SQL is invalid:

{sql}

Validation error:
{error_message}
{spec_block}

Fix the query.
Return ONLY corrected BigQuery SQL.
"""

            sql = llm_generate(repair_prompt)

    raise SafetyError("SQL repair failed after max retries.")