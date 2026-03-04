from bq_sql_analyst.eval.ast import extract_columns, extract_tables, has_limit


def test_extract_tables():
    assert extract_tables("SELECT * FROM analytics.events") == {"analytics.events"}


def test_extract_columns():
    assert extract_columns("SELECT user_id FROM t") == {"user_id"}
    assert extract_columns("SELECT COUNT(*) AS cnt FROM t") == {"cnt"}


def test_has_limit():
    assert has_limit("SELECT 1 LIMIT 10") is True
    assert has_limit("SELECT 1") is False
