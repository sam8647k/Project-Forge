"""Command-line interface."""
import asyncio
from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table
from forge.browser import PlaywrightBrowser
from forge.config import Settings
from forge.engine import TaskEngine
from forge.models import RunRecord, RunStatus
from forge.storage import Store

app = typer.Typer(no_args_is_help=True, help="Project Forge autonomous web-task agent")
console = Console()


def runtime() -> tuple[Settings, Store]:
    settings = Settings()
    return settings, Store(settings.database_url)


@app.command()
def run(prompt: str = typer.Argument(..., help="Objective for the agent")) -> None:
    """Execute an objective with bounded browser interaction."""
    async def main() -> None:
        settings, store = runtime()
        await store.initialize()
        record = RunRecord(prompt=prompt)
        await store.create_run(record)
        result = await TaskEngine(settings, store, lambda: PlaywrightBrowser(settings)).execute(record)
        console.print(f"[bold]{result.status.value}[/bold] · {result.id} · steps={result.step_count}")
        if result.error:
            console.print(f"[yellow]{result.error}[/yellow]")
        path = Path("reports") / f"{result.id}.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(result.summary, encoding="utf-8")
        console.print(f"Report: {path}")
    asyncio.run(main())


@app.command("list")
def list_runs() -> None:
    """List stored runs."""
    async def main() -> None:
        _, store = runtime()
        await store.initialize()
        table = Table("ID", "Status", "Steps", "Prompt")
        for item in await store.list_runs():
            table.add_row(item.id, item.status.value, str(item.step_count), item.prompt[:70])
        console.print(table)
    asyncio.run(main())


@app.command()
def show(run_id: str) -> None:
    """Display a report for a stored run."""
    async def main() -> None:
        _, store = runtime()
        await store.initialize()
        item = await store.get_run(run_id)
        if item is None:
            raise typer.BadParameter("Unknown run ID")
        # Website-supplied text is untrusted; do not interpret it as Rich markup.
        console.print(item.summary or f"{item.status.value}: report not yet available",
                      markup=False, highlight=False)
    asyncio.run(main())


@app.command()
def cancel(run_id: str) -> None:
    """Cancel a queued run; active workers need a worker signal."""
    async def main() -> None:
        _, store = runtime()
        await store.initialize()
        item = await store.get_run(run_id)
        if item is None:
            raise typer.BadParameter("Unknown run ID")
        if item.status != RunStatus.QUEUED:
            raise typer.BadParameter(f"Cannot cancel run in {item.status.value!r} state; only queued runs can be cancelled by this command")
        item.status = RunStatus.CANCELLED
        await store.update_run(item)
        console.print("Queued run cancelled.")
    asyncio.run(main())


if __name__ == "__main__":
    app()
