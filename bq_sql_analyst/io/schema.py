from __future__ import annotations

from pathlib import Path

import yaml

from bq_sql_analyst.models import SchemaSpec


def load_schema(path: str) -> SchemaSpec:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return SchemaSpec.model_validate(data)
