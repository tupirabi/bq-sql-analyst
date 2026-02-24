from __future__ import annotations

from typing import List
from pydantic import BaseModel, Field


class ColumnSpec(BaseModel):
    name: str
    type: str


class TableSpec(BaseModel):
    name: str
    columns: List[ColumnSpec] = Field(default_factory=list)


class SchemaSpec(BaseModel):
    tables: List[TableSpec] = Field(default_factory=list)