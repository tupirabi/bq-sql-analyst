from __future__ import annotations

FORBIDDEN_KEYWORDS = [
    "DELETE",
    "UPDATE",
    "MERGE",
    "CREATE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "INSERT",
]


class SafetyError(ValueError):
    pass


def assert_safe(sql: str) -> None:
    upper_sql = sql.upper()

    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in upper_sql:
            raise SafetyError(f"Forbidden keyword detected: {keyword}")


def ensure_limit(sql: str, default_limit: int = 1000) -> str:
    if "LIMIT" in sql.upper():
        return sql.strip()

    sql = sql.strip().rstrip(";")
    return f"{sql}\nLIMIT {default_limit}"