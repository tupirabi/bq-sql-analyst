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
        # Extract question from prompt (format: "Question: ...")
        question = ""
        for line in prompt.splitlines():
            if line.startswith("Question: "):
                question = line.removeprefix("Question: ").strip().lower()
                break

        # Return question-appropriate SQL for eval cases
        if "user_id" in question and "analytics.events" in question:
            return "SELECT user_id FROM analytics.events LIMIT 1000"
        if "count" in question and "user" in question:
            return "SELECT COUNT(*) AS user_count FROM analytics.events LIMIT 1000"

        return "SELECT 1 AS ok LIMIT 1000"