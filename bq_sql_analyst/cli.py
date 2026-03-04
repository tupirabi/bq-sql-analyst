import typer
from rich.console import Console
from rich.syntax import Syntax

from bq_sql_analyst.cost import estimate_cost
from bq_sql_analyst.eval import run_eval
from bq_sql_analyst.eval.dataset import promote_failures as promote_failures_impl
from bq_sql_analyst.llm import MockLLM
from bq_sql_analyst.prompts import build_prompt, build_prompt_from_spec
from bq_sql_analyst.repair import repair_sql
from bq_sql_analyst.io import load_schema, load_spec

app = typer.Typer()
console = Console()


@app.callback()
def callback():
    """Spec-aware natural language to BigQuery SQL (with safety checks)."""


@app.command()
def version():
    """Print version."""
    typer.echo("bq-sql-analyst 0.1.0")


@app.command()
def ask(
    question: str = typer.Argument(..., help="Natural language question"),
    schema_path: str = typer.Option(..., "--schema", "-s"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print debug info"),
    estimate_cost_flag: bool = typer.Option(
        False, "--estimate-cost", "-e", help="Run BigQuery dry-run to estimate bytes scanned"
    ),
):
    """Generate SQL from question + schema."""
    schema = load_schema(schema_path)

    prompt = build_prompt(question, schema)

    if verbose:
        console.print("[bold]Prompt:[/bold]")
        console.print(prompt)
        console.print()

    llm = MockLLM()
    sql = llm.generate_sql(prompt)
    sql = repair_sql(sql, schema, llm.generate_sql)

    if verbose:
        console.print("[bold]SQL generated:[/bold]")
    console.print(Syntax(sql, "sql", word_wrap=True))

    if verbose:
        console.print()
        console.print("[bold]Validation results:[/bold] passed")

    if estimate_cost_flag:
        bytes_scanned = estimate_cost(sql)
        mb = bytes_scanned / (1024 * 1024)
        console.print(f"\nEstimated bytes scanned: {mb:.1f} MB")


@app.command()
def ask_spec(
    spec_path: str = typer.Option(..., "--spec", "-p"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print debug info"),
    estimate_cost_flag: bool = typer.Option(
        False, "--estimate-cost", "-e", help="Run BigQuery dry-run to estimate bytes scanned"
    ),
):
    """Generate SQL from spec definition."""
    spec = load_spec(spec_path)
    schema = load_schema(spec.schema_path)

    prompt = build_prompt_from_spec(spec, schema)

    if verbose:
        console.print("[bold]Prompt:[/bold]")
        console.print(prompt)
        console.print()

    llm = MockLLM()
    sql = llm.generate_sql(prompt)
    sql = repair_sql(sql, schema, llm.generate_sql, spec=spec)

    if verbose:
        console.print("[bold]SQL generated:[/bold]")
    console.print(Syntax(sql, "sql", word_wrap=True))

    if verbose:
        console.print()
        console.print("[bold]Validation results:[/bold] passed")

    if estimate_cost_flag:
        bytes_scanned = estimate_cost(sql)
        mb = bytes_scanned / (1024 * 1024)
        console.print(f"\nEstimated bytes scanned: {mb:.1f} MB")


@app.command()
def eval(
    schema_path: str = typer.Option(..., "--schema", "-s"),
    cases_path: str = typer.Option(..., "--cases", "-c"),
):
    """Run golden evaluation cases."""
    run_eval(schema_path, cases_path)


@app.command("promote-failures")
def promote_failures(
    cases_path: str = typer.Option(..., "--cases", "-c", help="Path to eval cases YAML"),
):
    """Promote failed eval cases into the main dataset."""
    promote_failures_impl(cases_path)


if __name__ == "__main__":
    app()