# SentinelAI 🛡️

> Autonomous Security Operations & Incident Investigation — a reproducible, defensive, agentic-AI portfolio project.

**Status:** MVP (Packages 01–05 merged); Package 05.1 hardening in design — **not production ready**  
**Scope:** Local lab, synthetic security events, read-only analysis  
**Language:** Python 3.12, TypeScript  
**Goal:** Evidence-grounded incident triage, bounded investigations, structured reports and reproducible evaluation.

> ⚠️ The API has no authentication, RBAC or rate limiting, and the runtime database login is privileged.
> Keep all ports bound to `127.0.0.1` and use synthetic data only. See [Security model](docs/security.md).

## What SentinelAI does

1. Ingests and validates synthetic security events (FastAPI + Pydantic → PostgreSQL).
2. Detects brute force (ATT&CK T1110.001), password spraying (T1110.003) and network bursts with deterministic rules.
3. Investigates with a bounded LangGraph agent that may only decide to *search again* or *finish*; searches are read-only and scoped.
4. Writes structured reports whose findings reference retrieved evidence IDs, with an explicit `inconclusive` outcome.
5. Shows overview, investigations, evidence, agent trace and history in a local React SOC dashboard.
6. Compares the agent against a rule-based baseline on synthetic fixtures.

## Non-goals (MVP)

- No autonomous containment, host isolation, account disabling, or arbitrary shell commands.
- No real third-party log collection without authorization and privacy review.
- No use of an LLM verdict as a substitute for deterministic validation.

## Architecture

```mermaid
flowchart TD
    U[Analyst browser] --> D[SOC dashboard<br/>React + Nginx :8080]
    D --> API[FastAPI :8000]
    G[Synthetic events] -->|POST /api/v1/events| API
    API --> DB[(PostgreSQL 16)]
    API -->|POST /api/v1/investigations| A[LangGraph agent]
    A <-->|counts and attempts only| L[LLM provider<br/>mock / openai / ollama]
    A --> S[Read-only search<br/>READ ONLY + SET LOCAL ROLE]
    S --> DB
    S --> R[Deterministic detection]
    R --> P[Incident report<br/>evidence IDs]
    P --> DB
```

The planner never receives raw telemetry, SQL or credentials, and cannot supply query arguments.
Limits: 24 h / 100 events per scope, two searches, 20 s cooperative deadline, 64 output tokens per provider call.
Details: [Architecture](docs/architecture.md) · [Agentic AI core](docs/agentic-ai-core.md).

## Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic 2, SQLAlchemy 2, psycopg 3, Alembic, LangGraph, httpx |
| Database | PostgreSQL 16 |
| Frontend | React 19, TypeScript, Vite, Tailwind, TanStack Query, React Router, Recharts, Zod 4 |
| Tooling | uv, Ruff, mypy (strict), pytest (≥ 85 % coverage), Vitest, Playwright, pre-commit |
| Runtime | Docker Compose (`db`, `migrate`, `api`, `dashboard`), non-root, read-only, loopback ports |
| CI | Required checks: `quality (ubuntu-latest)`, `quality (windows-latest)`, `container`, `audit`, `secrets` |

## Quickstart

Prerequisites: Git, [uv](https://docs.astral.sh/uv/), Docker Desktop/Engine with Compose; Node 22 for frontend development.

```powershell
uv python install 3.12
uv sync --locked
$env:SENTINEL_DB_PASSWORD = "<choose a local password>"
docker compose up --build -d --wait
```

- API docs: http://127.0.0.1:8000/docs
- SOC dashboard: http://127.0.0.1:8080
- Stop: `docker compose down` (keeps the database volume)

The default LLM provider is `mock`; no API keys are needed. See [Development foundation](docs/development-foundation.md),
[Security data foundation](docs/security-data-foundation.md) and [SOC dashboard](docs/soc-dashboard.md) for tests and options.

## Implementation history

| Package | PR | Delivered |
|---|---|---|
| 01 Development foundation | [#15](https://github.com/mpeter-inf/sentinel-ai/pull/15) | uv, lint/type/test gates, FastAPI skeleton, Compose, security CI |
| 02 Security data foundation | [#16](https://github.com/mpeter-inf/sentinel-ai/pull/16) | Event schema, ingestion API, PostgreSQL + Alembic, synthetic dataset |
| 03 Security tooling & detection | [#18](https://github.com/mpeter-inf/sentinel-ai/pull/18) | Deterministic rules, read-only search tool, baseline CLI |
| 04 Agentic AI core | [#19](https://github.com/mpeter-inf/sentinel-ai/pull/19) | Bounded LangGraph agent, report API and persistence, provider adapters |
| 05 SOC dashboard | [#20](https://github.com/mpeter-inf/sentinel-ai/pull/20) | React analyst UI, dashboard APIs, Nginx with CSP |

**Next:** Package 05.1 — authentication, RBAC, rate limiting, database least privilege, versioned evaluation and
incident lifecycle — before Package 06 is re-scoped. See [Roadmap](docs/roadmap.md) and [Decisions](docs/decisions.md).

## Known limitations

- No API authentication, authorization or rate limiting; local development only.
- Runtime database login can write; the read-only investigator role is enforced only via `SET LOCAL ROLE`.
- Evaluation uses five synthetic development fixtures, not a held-out benchmark; no accuracy claims.
- Evidence validation checks ID membership and uniqueness, not semantic support.
- History is ordered by run UUID, not time; there is no incident lifecycle yet.
- The agent deadline is cooperative, not a hard cancellation.

## Documentation index

- [Prerequisites, resource sizing and dependencies](docs/requirements.md)
- [Readiness checklist](docs/readiness-checklist.md)
- [Scope, use cases and acceptance criteria](docs/scope.md)
- [Architecture and trust boundaries](docs/architecture.md)
- [Agent design](docs/agent-design.md) · [Agentic AI core](docs/agentic-ai-core.md)
- [Security tooling and detection engine](docs/security-tooling.md)
- [SOC dashboard](docs/soc-dashboard.md)
- [Security model](docs/security.md)
- [Implementation roadmap](docs/roadmap.md)
- [Evaluation plan](docs/evaluation.md)
- [Architecture decision records](docs/decisions.md)
- [Initial issue backlog](docs/backlog.md)
- [Getting started](docs/getting-started.md)

## Source references

- [LangGraph persistence and checkpointing](https://docs.langchain.com/oss/python/langgraph/persistence)
- [MITRE ATT&CK data](https://attack.mitre.org/resources/attack-data-and-tools/)
- [Wazuh quickstart](https://documentation.wazuh.com/current/quickstart.html)

## License

[MIT](LICENSE)
