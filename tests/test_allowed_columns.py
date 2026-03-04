import pytest

from bq_sql_analyst.models import ColumnSpec, SchemaSpec, TableSpec
from bq_sql_analyst.validation import SafetyError, assert_allowed_columns


def test_allowed_column_passes():
    schema = SchemaSpec(
        tables=[
            TableSpec(
                name="analytics.events",
                columns=[
                    ColumnSpec(name="user_id", type="STRING"),
                ],
            )
        ]
    )

    sql = "SELECT analytics.events.user_id FROM analytics.events LIMIT 10"
    assert_allowed_columns(sql, schema)


def test_unknown_column_fails():
    schema = SchemaSpec(
        tables=[
            TableSpec(
                name="analytics.events",
                columns=[
                    ColumnSpec(name="user_id", type="STRING"),
                ],
            )
        ]
    )

    sql = "SELECT analytics.events.revenue FROM analytics.events LIMIT 10"

    with pytest.raises(SafetyError):
        assert_allowed_columns(sql, schema)
