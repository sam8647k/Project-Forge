"""Bounded task orchestration."""
import asyncio
from collections.abc import Callable
from forge.browser import BrowserAgent
from forge.config import Settings
from forge.decision import ResponseInterpreter
from forge.models import RunRecord, RunStatus
from forge.report import compile_report
from forge.storage import Store


class TaskEngine:
    def __init__(self, settings: Settings, store: Store, browser_factory: Callable[[], BrowserAgent]) -> None:
        self.settings = settings
        self.store = store
        self.browser_factory = browser_factory
        self._cancelled: set[str] = set()

    def cancel(self, run_id: str) -> None:
        self._cancelled.add(run_id)

    async def execute(self, run: RunRecord) -> RunRecord:
        run.status = RunStatus.RUNNING
        await self.store.update_run(run)
        await self.store.event(run.id, "run_started", {})
        browser = self.browser_factory()
        interpreter = ResponseInterpreter(self.settings)
        exchanges: list[tuple[str, str]] = []
        prompt = run.prompt
        try:
            async with asyncio.timeout(self.settings.run_timeout_seconds):
                await browser.start()
                conversation_id = await browser.open_chat()
                await self.store.event(run.id, "browser_ready", {"conversation_id": conversation_id})
                for step in range(1, self.settings.max_steps + 1):
                    if run.id in self._cancelled:
                        run.status = RunStatus.CANCELLED
                        break
                    result = None
                    for attempt in range(self.settings.max_retries + 1):
                        try:
                            async with asyncio.timeout(self.settings.step_timeout_seconds):
                                result = await browser.submit(prompt)
                            break
                        except Exception as exc:
                            await self.store.event(run.id, "submit_retry", {
                                "step": step, "attempt": attempt + 1,
                                "max_attempts": self.settings.max_retries + 1,
                                "error": f"{type(exc).__name__}: {exc}"})
                            if attempt >= self.settings.max_retries:
                                raise
                            await asyncio.sleep(min(2 ** attempt, 8))
                    if result is None:
                        raise RuntimeError("Browser submit returned no result after retry loop")
                    run.step_count = step
                    exchanges.append((prompt, result.text))
                    await self.store.event(run.id, "response_received", {"step": step, "text": result.text,
                        "conversation_id": result.conversation_id})
                    decision = interpreter.interpret(result, step)
                    await self.store.event(run.id, "decision", decision.model_dump())
                    if decision.complete:
                        run.status = RunStatus.COMPLETED
                        break
                    if decision.paused:
                        run.status = RunStatus.PAUSED
                        run.error = decision.reason
                        break
                    prompt = decision.next_prompt or "Continue the objective."
                else:
                    run.status = RunStatus.PAUSED
                    run.error = "Maximum step budget reached; partial report retained for review."
        except TimeoutError:
            run.status = RunStatus.PAUSED
            run.error = "Execution timed out; partial results retained."
        except Exception as exc:
            run.status = RunStatus.FAILED
            run.error = f"{type(exc).__name__}: {exc}"
        finally:
            try:
                await browser.close()
            except Exception as exc:
                await self.store.event(run.id, "browser_close_error", {"error": str(exc)})
        run.summary = compile_report(run.prompt, exchanges, run.status.value)
        await self.store.update_run(run)
        await self.store.event(run.id, "run_finished", {"status": run.status.value, "error": run.error})
        return run
