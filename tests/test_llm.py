from bq_sql_analyst.llm import MockLLM


def test_mock_llm_returns_sql():
    llm = MockLLM()
    sql = llm.generate_sql("any prompt")
    assert "SELECT" in sql.upper()