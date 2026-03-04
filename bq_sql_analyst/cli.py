import typer
from rich.console import Console
from rich.syntax import Syntax

from bq_sql_analyst.eval import run_eval
from bq_sql_analyst.llm import MockLLM
from bq_sql_analyst.prompt import build_prompt
from bq_sql_analyst.repair import repair_sql
from bq_sql_analyst.safety import (
    assert_allowed_columns,
    assert_allowed_tables,
    assert_safe,
    assert_valid_sql,
    ensure_limit,
)
from bq_sql_analyst.schema import load_schema

app = typer.Typer()
console = Console()


@app.callback()
def callback():
    """Spec-aware natural language to BigQuery SQL (with safety checks)."""


@app.command()
def eval(
    schema_path: str = typer.Option(..., "--schema", "-s"),
    cases_path: str = typer.Option(..., "--cases", "-c"),
):
    """Run golden evaluation cases."""
    run_eval(schema_path, cases_path)


@app.command()
def version():
    """Print version."""
    typer.echo("bq-sql-analyst 0.1.0")


@app.command()
def ask(
    question: str = typer.Argument(..., help="Natural language question"),
    schema_path: str = typer.Option(..., "--schema", "-s", help="Path to schema YAML"),
):
    """Generate SQL from question + schema (Level 1)."""

    schema = load_schema(schema_path)

    prompt = build_prompt(question, schema)

    llm = MockLLM()
    sql = llm.generate_sql(prompt)

    sql = repair_sql(sql, schema, llm.generate_sql)
    sql = ensure_limit(sql)
    assert_safe(sql)
    assert_valid_sql(sql)
    assert_allowed_tables(sql, schema)
    assert_allowed_columns(sql, schema)

    console.print(Syntax(sql, "sql", word_wrap=True))


if __name__ == "__main__":
    app()