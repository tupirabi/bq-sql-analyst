import typer

app = typer.Typer(no_args_is_help=True)

@app.command()
def version() -> None:
    """Print version."""
    typer.echo("bq-sql-analyst 0.1.0")

def main() -> None:
    app()

if __name__ == "__main__":
    main()