"""Conservative response interpreter."""
from forge.config import Settings
from forge.models import Decision, StepResult


class ResponseInterpreter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def interpret(self, result: StepResult, step: int) -> Decision:
        text = result.text.strip()
        lower = text.casefold()
        if result.usage_exhausted:
            return Decision(action="pause", reason="Service usage/quota exhausted; a new chat does not reset usage.", paused=True)
        if result.requires_auth:
            return Decision(action="pause", reason="Target site requires user authentication.", paused=True)
        if result.blocked:
            return Decision(action="pause", reason="Target site returned a challenge, access denial, or rate limit.", paused=True)
        if not text:
            return Decision(action="pause", reason="Empty response; manual inspection required.", paused=True)
        if any(signal in lower for signal in self.settings.stop_signals):
            return Decision(action="complete", reason="Configured completion signal detected.", complete=True)
        if any(signal in lower for signal in self.settings.continuations):
            return Decision(action="continue", reason="Explicit continuation request detected.",
                next_prompt="Continue from the exact point where you stopped. Do not repeat previous content.")
        return Decision(action="review", reason="No explicit continuation or completion signal; verify objective coverage.",
            next_prompt="Review the original objective and work so far. Identify missing requirements. If complete, produce a consolidated final answer and explicitly state that the objective is complete. Otherwise continue with the next missing part.")
