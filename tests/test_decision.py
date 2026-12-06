from forge.config import Settings
from forge.decision import ResponseInterpreter
from forge.models import StepResult


def test_quota_pauses() -> None:
    d = ResponseInterpreter(Settings()).interpret(StepResult(text="quota exceeded", usage_exhausted=True), 1)
    assert d.paused and "does not reset" in d.reason


def test_continue_signal() -> None:
    d = ResponseInterpreter(Settings()).interpret(StepResult(text="Type continue to proceed."), 1)
    assert d.action == "continue" and d.next_prompt


def test_missing_signal_requests_review() -> None:
    d = ResponseInterpreter(Settings()).interpret(StepResult(text="First section follows."), 1)
    assert d.action == "review" and not d.complete


def test_auth_and_blocking_pause() -> None:
    i = ResponseInterpreter(Settings())
    assert i.interpret(StepResult(text="login", requires_auth=True), 1).paused
    assert i.interpret(StepResult(text="captcha", blocked=True), 1).paused
