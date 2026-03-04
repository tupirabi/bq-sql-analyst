"""BigQuery dry-run cost estimation."""

from __future__ import annotations

from google.cloud import bigquery


def estimate_cost(sql: str) -> int:
    """Return estimated bytes that would be scanned (dry run)."""
    client = bigquery.Client()
    job = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True))
    return job.total_bytes_processed
