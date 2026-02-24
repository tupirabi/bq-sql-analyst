from bq_sql_analyst.schema import load_schema


def test_schema_load(tmp_path):
    schema_file = tmp_path / "schema.yaml"

    schema_file.write_text(
        """
tables:
  - name: test.table
    columns:
      - { name: col1, type: STRING }
""",
        encoding="utf-8",
    )

    schema = load_schema(str(schema_file))

    assert schema.tables[0].name == "test.table"
    assert schema.tables[0].columns[0].name == "col1"