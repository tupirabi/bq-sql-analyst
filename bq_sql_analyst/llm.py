from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class LLMProvider(Protocol):
    def generate_sql(self, prompt: str) -> str:
        ...


@dataclass
class MockLLM:
    """
    Deterministic mock provider for Level 1.
    Allows testing without external API calls.
    """

    def generate_sql(self, prompt: str) -> str:
        # Very naive deterministic output for now.
        # We will replace this in Level 2.
        return "SELECT 1 AS ok LIMIT 1000"