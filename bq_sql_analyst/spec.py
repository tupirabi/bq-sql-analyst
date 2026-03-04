from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import yaml
from pydantic import BaseModel, Field


class RequiredColumn(BaseModel):
    name: str
    type: Optional[str] = None  # optional for now


class Constraints(BaseModel):
    require_limit: bool = True
    default_limit: int = 1000

    # Simple v1 constraint (upgrade later to real AST checks)
    date_range_days: Optional[int] = None
    date_column: Optional[str] = None  # e.g. "event_date"


class QuerySpec(BaseModel):
    question: str
    schema_path: str
    constraints: Constraints = Field(default_factory=Constraints)
    required_columns: List[RequiredColumn] = Field(default_factory=list)


def load_spec(path: str) -> QuerySpec:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return QuerySpec.model_validate(data)