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


def promote_failures(target_file: str) -> None:
    """Promote captured failures into eval cases file."""
    if not DATASET_FILE.exists():
        return

    failures = yaml.safe_load(DATASET_FILE.read_text(encoding="utf-8")) or {}
    failure_cases = failures.get("cases", [])

    if not failure_cases:
        return

    target = Path(target_file)
    if target.exists():
        target_data = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
    else:
        target_data = {}

    target_data.setdefault("cases", [])

    for f in failure_cases:
        target_data["cases"].append(
            {
                "name": f["question"],
                "question": f["question"],
                "require_limit": True,
            }
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(yaml.safe_dump(target_data, sort_keys=False), encoding="utf-8")
