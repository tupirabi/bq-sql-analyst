import pytest

from bq_sql_analyst.models import SchemaSpec, TableSpec
from bq_sql_analyst.validation import SafetyError, assert_allowed_tables


def test_allowed_table_passes():
    schema = SchemaSpec(
        tables=[TableSpec(name="analytics.events", columns=[])]
    )

    sql = "SELECT * FROM analytics.events LIMIT 10"
    assert_allowed_tables(sql, schema)


def test_unknown_table_fails():
    schema = SchemaSpec(
        tables=[TableSpec(name="analytics.events", columns=[])]
    )

    sql = "SELECT * FROM other.table LIMIT 10"

    with pytest.raises(SafetyError):
        assert_allowed_tables(sql, schema)