from __future__ import annotations

from pathlib import Path

import yaml

from bq_sql_analyst.eval.ast import extract_columns, extract_tables, has_limit
from bq_sql_analyst.eval.dataset import record_failure
from bq_sql_analyst.io import load_schema
from bq_sql_analyst.llm import MockLLM
from bq_sql_analyst.prompts import build_prompt
from bq_sql_analyst.repair import repair_sql


def run_eval(schema_path: str, cases_path: str) -> None:
    schema = load_schema(schema_path)

    cases_data = yaml.safe_load(Path(cases_path).read_text(encoding="utf-8")) or {}
    cases = cases_data.get("cases", [])

    llm = MockLLM()

    total = len(cases)
    passed = 0

    for case in cases:
        question = case["question"]

        prompt = build_prompt(question, schema)

        sql = llm.generate_sql(prompt)

        sql = repair_sql(sql, schema, llm.generate_sql)

        tables = extract_tables(sql)
        columns = extract_columns(sql)

        ok = True

        if "expected_tables" in case:
            if not set(case["expected_tables"]).issubset(tables):
                ok = False

        if "expected_columns" in case:
            if not set(case["expected_columns"]).issubset(columns):
                ok = False

        if case.get("require_limit"):
            if not has_limit(sql):
                ok = False

        if ok:
            print(f"[PASS] {case['name']}")
            passed += 1
        else:
            print(f"[FAIL] {case['name']}")
            print("Generated SQL:", sql)
            record_failure(case["question"], sql)

    print(f"\nSummary: {passed}/{total} passed")
