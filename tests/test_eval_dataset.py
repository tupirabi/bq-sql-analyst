import yaml

from bq_sql_analyst.eval.dataset import promote_failures, record_failure


def test_record_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "bq_sql_analyst.eval.dataset.DATASET_FILE", tmp_path / "failures.yaml"
    )
    record_failure("q1", "SELECT 1")
    record_failure("q2", "SELECT 2")
    data = yaml.safe_load((tmp_path / "failures.yaml").read_text())
    assert len(data["cases"]) == 2
    assert data["cases"][0]["question"] == "q1"
    assert data["cases"][0]["generated_sql"] == "SELECT 1"


def test_promote_failures(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "bq_sql_analyst.eval.dataset.DATASET_FILE", tmp_path / "failures.yaml"
    )
    (tmp_path / "failures.yaml").write_text(
        "cases:\n  - question: q1\n    generated_sql: SELECT 1\n",
        encoding="utf-8",
    )
    target = tmp_path / "cases.yaml"
    promote_failures(str(target))
    data = yaml.safe_load(target.read_text())
    assert len(data["cases"]) == 1
    assert data["cases"][0]["name"] == "q1"
    assert data["cases"][0]["require_limit"] is True


def test_promote_failures_empty_does_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "bq_sql_analyst.eval.dataset.DATASET_FILE", tmp_path / "nonexistent.yaml"
    )
    target = tmp_path / "cases.yaml"
    promote_failures(str(target))
    assert not target.exists()
