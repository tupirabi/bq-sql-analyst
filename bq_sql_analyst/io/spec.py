from __future__ import annotations

from pathlib import Path

import yaml

from bq_sql_analyst.models import QuerySpec


def load_spec(path: str) -> QuerySpec:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return QuerySpec.model_validate(data)
