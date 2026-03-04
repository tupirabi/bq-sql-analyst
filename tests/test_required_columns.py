import pytest

from bq_sql_analyst.models import QuerySpec, RequiredColumn
from bq_sql_analyst.validation import SafetyError, assert_required_columns


def test_required_columns_pass():
    spec = QuerySpec(
        question="q",
        schema_path="x",
        required_columns=[RequiredColumn(name="dau")],
    )
    assert_required_columns("SELECT 1 AS dau LIMIT 10", spec)


def test_required_columns_fail():
    spec = QuerySpec(
        question="q",
        schema_path="x",
        required_columns=[RequiredColumn(name="dau")],
    )
    with pytest.raises(SafetyError):
        assert_required_columns("SELECT 1 AS x LIMIT 10", spec)