# SentinelAI 🛡️

> Autonomous Security Operations & Incident Investigation — a reproducible, defensive, agentic-AI portfolio project.

**Status:** Planning / Pre-MVP  
**Scope:** Local lab, synthetic security events, read-only analysis  
**Language:** Python 3.12+  
**Goal:** Evidence-grounded incident triage, iterative investigations, structured reports, and reproducible evaluation.

## What SentinelAI does

1. Ingest and normalize synthetic security events.
2. Identify incidents and triage their priority.
3. Investigate with read-only tools and persist the evidence trail.
4. Request further evidence when needed (bounded re-planning loop).
5. Write structured reports including evidence IDs and uncertainty.
6. Evaluate against labeled benign and malicious test cases.

## Non-goals (MVP)

- No autonomous containment, host isolation, account disabling, or arbitrary shell commands.
- No real third-party log collection without authorization and privacy review.
- No use of an LLM verdict as a substitute for deterministic validation.

## Prerequisites

- Host: 16 GB RAM recommended (8 GB possible for a small hosted-LLM setup); 4–8 CPU cores; 30–50 GB SSD recommended.
- Python 3.12+, Git, Docker Engine/Desktop with Compose plugin.
- Optional API credential for a hosted LLM **or** a reachable local model endpoint.
- Local, controlled test lab and synthetic/redacted data.
- Basic familiarity with Python, JSON, REST, Docker, Git, SQL and security event terminology.

See [Requirements](docs/requirements.md) and [Readiness Checklist](docs/readiness-checklist.md).

## Proposed MVP architecture

```mermaid
flowchart TD
    A[Synthetic Event Generator] --> B[FastAPI Ingestion + Pydantic]
    B --> C[(PostgreSQL)]
    C --> D[LangGraph Investigator]
    D --> E[Read-only Log Query Tools]
    E --> C
    D --> F[Evidence Validator]
    F -->|Insufficient evidence, within budget| D
    F -->|Complete or stopped| G[Incident Report]
    G --> H[Streamlit Dashboard]
    D --> I[(Checkpoint / Trace Store)]
```

## Initial stack

Python, FastAPI, Pydantic, LangGraph, PostgreSQL, Streamlit, pytest, Ruff, Docker Compose, GitHub Actions. Optional later: Wazuh, OpenSearch, MITRE ATT&CK STIX, Qdrant, Langfuse.

## Setup roadmap

1. Complete [Readiness Checklist](docs/readiness-checklist.md).
2. Review [Scope & Acceptance Criteria](docs/scope.md).
3. Implement schemas, data generator, and ingestion API.
4. Add a read-only log query tool, bounded agent graph, and evidence-aware report.
5. Build benchmark dataset *before* tuning the agent.
6. Add dashboard and CI checks; record measurements.

> This repository is a **documentation and planning starter**, not an executable application. Do not run `docker compose up` until implementation files have been added.

## Documentation index

- [Prerequisites, resource sizing and dependencies](docs/requirements.md)
- [Interactive-style Markdown readiness checklist](docs/readiness-checklist.md)
- [Scope, use cases and acceptance criteria](docs/scope.md)
- [Architecture and trust boundaries](docs/architecture.md)
- [Security model](docs/security.md)
- [Implementation roadmap](docs/roadmap.md)
- [Evaluation plan](docs/evaluation.md)
- [Open decisions / ADRs](docs/decisions.md)
- [GitHub issue backlog](docs/backlog.md)

## Proposed repository layout

```text
sentinelai/
├── README.md
├── docs/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/           # Add on first code milestone
├── src/sentinelai/          # Implement during Phase 1+
│   ├── api/
│   ├── agents/
│   ├── orchestration/
│   ├── ingestion/
│   ├── tools/
│   ├── schemas/
│   └── policies/
├── datasets/                # Synthetic only
├── evaluation/
├── tests/
└── frontend/
```

## Source references

- [LangGraph persistence and checkpointing](https://docs.langchain.com/oss/python/langgraph/persistence)
- [MITRE ATT&CK data](https://attack.mitre.org/resources/attack-data-and-tools/)
- [Wazuh quickstart](https://documentation.wazuh.com/current/quickstart.html)

## License

Choose and add a license before publication (e.g. MIT or Apache-2.0); no license is granted by this starter alone.

## Additional design notes

- [Getting started](docs/getting-started.md)
- [Agent design](docs/agent-design.md)
