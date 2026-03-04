import pytest

from bq_sql_analyst.validation import SafetyError, assert_valid_sql


def test_valid_sql():
    assert_valid_sql("SELECT 1 AS ok LIMIT 10")


def test_invalid_sql():
    with pytest.raises(SafetyError):
        assert_valid_sql("SELEC WRONG SYNTAX")