# SentinelAI readiness checklist

> Mark items as completed only after validation. Priorities: **P0** before coding, **P1** before MVP release, **P2** for subsequent iterations.

## P0 — Environment and safety

- [ ] Define project scope and non-goals (read-only incident analysis for MVP).
- [ ] Confirm access to a local development machine (recommended >=16 GB RAM, >=30 GB SSD free).
- [ ] Install Python 3.12+, Git, Docker and Compose plugin.
- [ ] Create the GitHub repository and enable issue tracking.
- [ ] Choose hosted or local LLM; confirm availability and a spend/usage cap.
- [ ] Establish a dedicated test lab; do not query systems without permission.
- [ ] Use synthetic/redacted logs and document dataset provenance.
- [ ] Set up `.gitignore`, secret scanning and `.env.example` without credentials.
- [ ] Define least-privilege, read-only tool policy and network exposure limits.

## P1 — Platform and agent

- [ ] Document event, alert, incident and evidence schemas.
- [ ] Implement event generator and 3+ labeled incident scenarios plus benign controls.
- [ ] Implement event normalization and persistence in PostgreSQL.
- [ ] Implement read-only log search with bounded filters and pagination.
- [ ] Implement triage baseline without LLM (rule-based comparison).
- [ ] Implement one LangGraph investigation agent, state and checkpointing.
- [ ] Implement structured result validation and evidence references.
- [ ] Add max iterations, timeout, token and cost budgets.
- [ ] Add a report generator that distinguishes facts, inferences and unknowns.
- [ ] Add incident dashboard and reproducible demo walkthrough.
- [ ] Add unit/integration tests and CI lint/test checks.

## P1 — Evaluation and portfolio release

- [ ] Prepare an evaluation split kept separate from prompts and development fixtures.
- [ ] Label incident type, severity, expected evidence and benign/malicious classification.
- [ ] Record precision, recall, F1, false positives and investigation success.
- [ ] Record per-run latency, token usage, cost, number of tool calls and failed investigations.
- [ ] Test misleading and prompt-injection content embedded in untrusted logs.
- [ ] Test that unauthorized tool calls are rejected.
- [ ] Publish architecture diagram, threat model, constraints, limitations and screenshots.

## P2 — Extensions

- [ ] Add MITRE ATT&CK mapping from versioned STIX data.
- [ ] Add SIEM adapter (Wazuh) behind a read-only interface.
- [ ] Add separate triage/investigation/critic agents and compare to single agent.
- [ ] Add persistent case memory with provenance and poisoning protection.
- [ ] Add analyst approval and incident-response playbooks (no active response by default).
- [ ] Add observability tracing, retention and dashboard metrics.
