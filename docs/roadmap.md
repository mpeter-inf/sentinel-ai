# Implementation roadmap

Indicative solo-developer schedule; change it based on experience.

## Phase 0 — Preparation (1–3 days)

- Establish repository, README, docs, `.gitignore`, security policy and issue backlog.
- Confirm compute, LLM endpoint, development software and lab boundary.
- Select three attack-like and three benign lookalike scenarios.

## Phase 1 — Data and API (week 1)

- Define typed event/evidence schemas and sample fixtures.
- Build event generator and validate ingestion.
- Persist normalized events in PostgreSQL; add read-only queries.
- Add tests for malformed events, timestamps and schema edge cases.

## Phase 2 — Single-agent workflow (week 2)

- Implement LangGraph state, planner, tool router and bounded loop.
- Implement validated tools and evidence-grounded report schema.
- Add checkpointing, tracing and error handling.

## Phase 3 — End-to-end MVP (week 3)

- Add dashboard and incident replay.
- Add known-incident and benign sample scenarios.
- Write reproducible quickstart and end-to-end test.

## Phase 4 — Quality and evaluation (week 4)

- Freeze a holdout evaluation dataset.
- Compare against a non-agent rule-based baseline.
- Measure performance, cost, uncertainty handling and tool-call failures.
- Add injection and authorization negative tests.

## Phase 5 — Portfolio polish (week 5)

- Publish test results, architecture diagram, threat model, screenshots and video.
- Document honest limitations and next milestones.

## Optional next phases

- Integrate Wazuh / OpenSearch.
- Add MITRE ATT&CK and enrichment.
- Split into multiple specialized agents and prove the benefit experimentally.
- Add memory with strict source validation.
