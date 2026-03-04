from bq_sql_analyst.spec import load_spec


def test_load_spec(tmp_path):
    p = tmp_path / "spec.yaml"
    p.write_text(
        """
question: "Hello"
schema_path: "examples/schema.yaml"
constraints:
  require_limit: true
required_columns:
  - name: "x"
""",
        encoding="utf-8",
    )

    spec = load_spec(str(p))
    assert spec.question == "Hello"
    assert spec.required_columns[0].name == "x"