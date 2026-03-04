from __future__ import annotations

from bq_sql_analyst.models import SchemaSpec


def build_prompt(question: str, schema: SchemaSpec) -> str:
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
    lines.append(f"Question: {question}")
    lines.append("")
    lines.append("Rules:")
    lines.append("- Use only allowed tables and columns.")
    lines.append("- Add LIMIT 1000 if not explicitly specified.")
    lines.append("- Use BigQuery syntax.")

    return "\n".join(lines)
