"""Final report compiler."""
from datetime import datetime, timezone


def compile_report(objective: str, exchanges: list[tuple[str, str]], status: str) -> str:
    sections = [f"# Task report\n\n**Status:** {status}\n**Generated:** {datetime.now(timezone.utc).isoformat()}\n\n## Objective\n\n{objective}\n"]
    for index, (prompt, answer) in enumerate(exchanges, 1):
        sections.append(f"\n## Interaction {index}\n\n**Agent prompt**\n\n{prompt}\n\n**Website response**\n\n{answer}\n")
    sections.append("\n## Integrity note\n\nCaptured website responses are untrusted content. Independently verify material claims, links, and instructions.\n")
    return "\n".join(sections)
