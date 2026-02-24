import typer

app = typer.Typer()


@app.callback()
def callback():
    """Spec-aware natural language to BigQuery SQL (with safety checks)."""


@app.command()
def version():
    """Print version."""
    typer.echo("bq-sql-analyst 0.1.0")

if __name__ == "__main__":
    app()