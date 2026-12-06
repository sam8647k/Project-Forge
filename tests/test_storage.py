import pytest
from forge.models import RunRecord, RunStatus
from forge.storage import Store


@pytest.mark.asyncio
async def test_run_round_trip(tmp_path) -> None:
    store = Store(f"sqlite+aiosqlite:///{tmp_path / 'forge.db'}")
    await store.initialize()
    run = RunRecord(prompt="Test objective")
    await store.create_run(run)
    loaded = await store.get_run(run.id)
    assert loaded is not None and loaded.prompt == run.prompt
    assert loaded.status == RunStatus.QUEUED


def test_in_memory_database_is_rejected_explicitly() -> None:
    with pytest.raises(ValueError, match="In-memory SQLite is unsupported"):
        Store("sqlite+aiosqlite:///:memory:")
