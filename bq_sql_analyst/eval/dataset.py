"""Capture failing eval cases for dataset building."""

from __future__ import annotations

from pathlib import Path

import yaml

DATASET_FILE = Path("eval_dataset/failures.yaml")


def record_failure(question: str, sql: str) -> None:
    """Append a failed case to the failures dataset."""
    DATASET_FILE.parent.mkdir(parents=True, exist_ok=True)

    if DATASET_FILE.exists():
        data = yaml.safe_load(DATASET_FILE.read_text(encoding="utf-8")) or {}
    else:
        data = {}

    data.setdefault("cases", []).append(
        {
            "question": question,
            "generated_sql": sql,
        }
    )

    DATASET_FILE.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
