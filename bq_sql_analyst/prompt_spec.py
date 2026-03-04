from __future__ import annotations

from bq_sql_analyst.models import SchemaSpec
from bq_sql_analyst.spec import QuerySpec


def build_prompt_from_spec(spec: QuerySpec, schema: SchemaSpec) -> str:
    lines: list[str] = []

    lines.append("You are a senior data engineer.")
    lines.append("Write BigQuery Standard SQL.")
    lines.append("Return ONLY valid SQL. No markdown. No explanations.")
    lines.append("")

    lines.append("Allowed tables and columns:")
    for table in schema.tables:
        lines.append(f"- {table.name}")
        for column in table.columns:
            lines.append(f"  - {column.name} ({column.type})")

    lines.append("")
    lines.append(f"Question: {spec.question}")
    lines.append("")

    if spec.required_columns:
        lines.append("Required output columns (must appear in SELECT as column or alias):")
        for rc in spec.required_columns:
            lines.append(f"- {rc.name}")
        lines.append("")

    lines.append("Constraints:")
    if spec.constraints.require_limit:
        lines.append(f"- Must include LIMIT (default {spec.constraints.default_limit} if unspecified).")
    if spec.constraints.date_range_days and spec.constraints.date_column:
        lines.append(
            f"- Must filter last {spec.constraints.date_range_days} days using column '{spec.constraints.date_column}'."
        )

    lines.append("")
    lines.append("Rules:")
    lines.append("- Use only allowed tables and columns.")
    lines.append("- Use BigQuery syntax.")
    lines.append("- Prefer explicit table qualifiers when ambiguous.")
    return "\n".join(lines)