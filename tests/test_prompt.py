from bq_sql_analyst.models import ColumnSpec, SchemaSpec, TableSpec
from bq_sql_analyst.prompts import build_prompt


def test_prompt_contains_schema():
    schema = SchemaSpec(
        tables=[
            TableSpec(
                name="analytics.events",
                columns=[
                    ColumnSpec(name="user_id", type="STRING"),
                    ColumnSpec(name="country", type="STRING"),
                ],
            )
        ]
    )

    prompt = build_prompt("Count users by country", schema)

    assert "analytics.events" in prompt
    assert "user_id (STRING)" in prompt
    assert "Question: Count users by country" in prompt