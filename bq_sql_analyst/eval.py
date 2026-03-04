from __future__ import annotations

from pathlib import Path

import yaml

from bq_sql_analyst.llm import MockLLM
from bq_sql_analyst.prompt import build_prompt
from bq_sql_analyst.repair import repair_sql
from bq_sql_analyst.schema import load_schema


def run_eval(schema_path: str, cases_path: str) -> None:
    schema = load_schema(schema_path)
    cases_data = yaml.safe_load(Path(cases_path).read_text())
    cases = cases_data["cases"]

    llm = MockLLM()

    total = len(cases)
    passed = 0

    for case in cases:
        prompt = build_prompt(case["question"], schema)
        sql = llm.generate_sql(prompt)
        sql = repair_sql(sql, schema, llm.generate_sql)

        if all(expected in sql for expected in case["expected_contains"]):
            print(f"[PASS] {case['name']}")
            passed += 1
        else:
            print(f"[FAIL] {case['name']}")
            print("Generated SQL:", sql)

    print(f"\nSummary: {passed}/{total} passed")