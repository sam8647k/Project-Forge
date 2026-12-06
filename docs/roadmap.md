# Roadmap

## Phase 1 — Foundation (current)
- [x] Domain models, typed settings, and CLI
- [x] Browser adapter protocol and Playwright skeleton
- [x] Bounded execution and basic response interpretation
- [x] SQLite event persistence and Markdown reporting
- [x] Pause on quota, auth, or access blocks
- [x] Initial unit tests

## Phase 2 — Robust interaction
- [ ] Streaming completion detection based on stable response text
- [ ] Versioned site adapters and selector diagnostics
- [ ] Context-summary handoff between permitted conversations
- [ ] Cancellation across worker processes
- [ ] Local fake-site integration tests

## Phase 3 — Scheduling and operations
- [ ] APScheduler with explicit timezone and misfire policy
- [ ] Recurring run history and duplicate prevention
- [ ] Background worker, recovery, and concurrency limits
- [ ] Dashboard and notifications

## Phase 4 — Production hardening
- [ ] Authenticated API and multi-user isolation
- [ ] Encrypted secrets, audit log, and retention controls
- [ ] Domain/action allowlists and approval gates
- [ ] Metrics, tracing, structured logs, and alerts
- [ ] Dependency scanning and security review

## Acceptance criteria
- Blocked or failed sessions never report success.
- A usage limit pauses instead of spawning chats to evade it.
- Every interaction is bounded and durably recorded.
- Website content cannot change the objective or agent policy.
- Cancellation is honored before the next external action.
- Reports preserve the objective and every captured response segment.
