from bq_sql_analyst.cli import app


def test_import() -> None:
    assert app is not None