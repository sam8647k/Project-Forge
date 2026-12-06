# Architecture

The runtime is split into a CLI/scheduler, bounded task engine, browser adapter, response interpreter, SQLite event store, and report compiler.

## Trust boundaries

The target website is external and may return prompt injection, fake controls, phishing links, or instructions conflicting with the user's objective. Website text is evidence, not authority. The agent must not follow arbitrary embedded instructions, reveal secrets, execute downloads, run code, or perform account-changing actions. Require human confirmation for consequential actions.

## Completion

A response saying "done" is not sufficient evidence by itself. The MVP recognizes configured completion phrases and otherwise asks for an objective-coverage review. Production should add a structured completion contract and let users inspect the evidence before finalizing.

## Context and usage limits

Conversation context overflow may be handled by starting another conversation only where the service explicitly permits it, transferring a compact summary of objective, verified findings, unresolved questions, and citations. Account quotas, rate limits, authentication gates, and anti-automation challenges must pause execution. New chats do not reset usage and must not be used to evade restrictions.

## Reliability

Execution is bounded by steps and timeouts. Responses and decisions are persisted. Production needs encrypted secret storage, retention controls, process supervision, multi-user isolation, and operational monitoring.
