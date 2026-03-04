from __future__ import annotations

import ast
import re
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
        # Repair prompt: extract required columns and return compliant SQL
        if "The following BigQuery SQL is invalid:" in prompt and "Required output columns:" in prompt:
            match = re.search(r"Required output columns: (\[.*?\])", prompt)
            if match:
                try:
                    required = ast.literal_eval(match.group(1))
                    if required == ["country", "dau"]:
                        return """SELECT country, COUNT(DISTINCT user_id) AS dau
FROM analytics.events
WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY country
LIMIT 200"""
                except (ValueError, SyntaxError):
                    pass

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
        # ask-spec: DAU by country for last 30 days
        if "dau" in question and "country" in question:
            return """SELECT country, COUNT(DISTINCT user_id) AS dau
FROM analytics.events
WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY country
LIMIT 200"""

        return "SELECT 1 AS ok LIMIT 1000"