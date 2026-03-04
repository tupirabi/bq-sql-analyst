"""Load schema and spec from YAML files."""

from bq_sql_analyst.io.schema import load_schema
from bq_sql_analyst.io.spec import load_spec

__all__ = ["load_schema", "load_spec"]
