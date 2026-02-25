from bq_sql_analyst.models import ColumnSpec, SchemaSpec, TableSpec
from bq_sql_analyst.repair import repair_sql


def test_repair_loop_success():
    schema = SchemaSpec(
        tables=[
            TableSpec(
                name="analytics.events",
                columns=[ColumnSpec(name="user_id", type="STRING")],
            )
        ]
    )

    calls = []

    def fake_llm(prompt: str) -> str:
        calls.append(prompt)
        # First call returns invalid SQL
        if len(calls) == 1:
            return "SELECT bad_column FROM analytics.events"
        # Second call returns corrected SQL
        return "SELECT analytics.events.user_id FROM analytics.events LIMIT 10"

    result = repair_sql(
        "SELECT bad_column FROM analytics.events",
        schema,
        fake_llm,
    )

    assert "user_id" in result