"""Data models for schema and spec."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ColumnSpec(BaseModel):
    name: str
    type: str


class TableSpec(BaseModel):
    name: str
    columns: List[ColumnSpec] = Field(default_factory=list)


class SchemaSpec(BaseModel):
    tables: List[TableSpec] = Field(default_factory=list)


class RequiredColumn(BaseModel):
    name: str
    type: Optional[str] = None


class Constraints(BaseModel):
    require_limit: bool = True
    default_limit: int = 1000
    date_range_days: Optional[int] = None
    date_column: Optional[str] = None


class QuerySpec(BaseModel):
    question: str
    schema_path: str
    constraints: Constraints = Field(default_factory=Constraints)
    required_columns: List[RequiredColumn] = Field(default_factory=list)


__all__ = [
    "ColumnSpec",
    "Constraints",
    "QuerySpec",
    "RequiredColumn",
    "SchemaSpec",
    "TableSpec",
]
