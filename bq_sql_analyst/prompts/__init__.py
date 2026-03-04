"""Prompt building for LLM SQL generation."""

from bq_sql_analyst.prompts.prompt import build_prompt
from bq_sql_analyst.prompts.prompt_spec import build_prompt_from_spec

__all__ = ["build_prompt", "build_prompt_from_spec"]
