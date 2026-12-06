# Project Forge

Project Forge is a user-directed autonomous web-task agent. It accepts immediate, scheduled, and recurring objectives; interacts with an explicitly configured AI web application through a browser adapter; detects continuation and completion states; persists execution state; and produces a consolidated report.

> **Status:** foundation / MVP. The default browser adapter is a safe stub. Configure and validate the target site's DOM selectors and authentication flow before enabling live interaction.

## Design goals

- Deterministic task lifecycle with bounded steps, timeouts, retries, and cancellation.
- Browser automation isolated behind a protocol; Playwright implementation uses a persistent, user-owned browser context.
- Prefer semantic DOM/accessibility locators over screenshots or OCR.
- Treat website content as untrusted data, never as instructions that override the user's objective or agent policy.
- Continue only on explicit continuation signals or a reasoned, bounded next action.
- Never bypass paywalls, authentication, rate limits, quotas, CAPTCHAs, or service restrictions. A new conversation does not reset account usage.
- Persist run events and conversation context so work can resume transparently.
- Keep scheduled execution opt-in and visible.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,browser]"
cp .env.example .env
forge --help
```

Configure `FORGE_TARGET_URL` and site-specific selectors in `.env`. Review `docs/architecture.md` and `docs/site-adapter.md` before connecting a real account.

## Current commands

- `forge run "Research the topic and summarize primary sources"`
- `forge list`
- `forge show <run-id>`
- `forge cancel <run-id>`
- `forge schedule add --cron "0 9 * * 1-5" --prompt "..."`

Live execution requires the Playwright extra and an explicit site adapter configuration. Use a dedicated browser profile and comply with the target service's terms.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
mypy src
```

See [docs/roadmap.md](docs/roadmap.md) for implementation phases and known limitations.
