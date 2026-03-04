import pytest

from bq_sql_analyst.validation import SafetyError, assert_safe, ensure_limit


def test_forbidden_statement():
    with pytest.raises(SafetyError):
        assert_safe("DELETE FROM users")


def test_limit_is_added():
    sql = "SELECT * FROM table"
    out = ensure_limit(sql)
    assert "LIMIT" in out.upper()


def test_limit_not_duplicated():
    sql = "SELECT * FROM table LIMIT 10"
    out = ensure_limit(sql)
    assert out.count("LIMIT") == 1
