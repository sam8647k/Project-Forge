import pytest
from forge.config import Settings
from forge.engine import TaskEngine
from forge.models import RunRecord, StepResult, RunStatus
from forge.storage import Store


class FlakyBrowser:
    def __init__(self) -> None:
        self.attempts = 0
        self.closed = False

    async def start(self) -> None:
        return None

    async def open_chat(self) -> str:
        return "test-conversation"

    async def submit(self, prompt: str) -> StepResult:
        self.attempts += 1
        if self.attempts == 1:
            raise RuntimeError("temporary network failure")
        return StepResult(text="Task complete.")

    async def new_chat(self) -> str:
        return "new-test-conversation"

    async def close(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_engine_retries_transient_submit_failure(tmp_path) -> None:
    store = Store(f"sqlite+aiosqlite:///{tmp_path / 'engine.db'}")
    await store.initialize()
    run = RunRecord(prompt="Test objective")
    await store.create_run(run)
    browser = FlakyBrowser()
    settings = Settings(max_retries=1, max_steps=2, run_timeout_seconds=30)
    result = await TaskEngine(settings, store, lambda: browser).execute(run)
    assert browser.attempts == 2
    assert browser.closed
    assert result.status == RunStatus.COMPLETED
    assert result.step_count == 1
