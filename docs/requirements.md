# Requirements and resources

## Hardware estimates

These values are planning estimates for **SentinelAI**, not official minimums of its dependencies.

| Profile | RAM | CPU | Free disk | Notes |
|---|---:|---:|---:|---|
| Tiny prototype | 8 GB | 4 cores | 10–20 GB | Hosted LLM, small fixtures, minimal database |
| Recommended MVP | 16 GB | 4–8 cores | 30–50 GB | Docker, PostgreSQL, API and UI |
| Full lab | 32–64 GB | 8–12+ cores | 100+ GB | Wazuh, indexer, dashboard, optional local LLM |

A GPU is **not required** when the agent calls a hosted model. Local-model hardware requirements depend on model quantization, context window and concurrency. Check the current Wazuh requirements before provisioning the full lab: https://documentation.wazuh.com/current/quickstart.html

## Required software

- [ ] Git and a GitHub account with access to the chosen repository
- [ ] Python 3.12 or later and a project dependency manager (uv or pip)
- [ ] Docker + `docker compose` plugin
- [ ] Editor with Python support (VS Code, PyCharm, etc.)
- [ ] PostgreSQL (container for MVP)
- [ ] LLM endpoint and configuration (hosted API or local model)
- [ ] pytest, Ruff and pre-commit / CI lint checks

## Required knowledge

- Python type hints, virtual environments, error handling and unit tests
- REST, JSON and API authentication
- Git workflow: commits, branches, PR review
- Docker images, volumes, networks, Compose
- SQL basics, schema migrations
- Security events vs alerts vs incidents; IOCs, timestamps, evidence provenance
- LLM tool calling, structured output, bounded execution

## Operational requirements

- Lab-only or explicitly authorized sources. Synthetic data preferred.
- Document retention and deletion policy; do not commit secrets or personal information.
- Local services bind to localhost by default; explicitly enable authentication before any network exposure.
- Tools default to read-only; no arbitrary execution privileges.
- A fixed iteration limit, runtime limit and token/cost budget per investigation.
- Deterministic validation for tool parameters, evidence IDs, and report schemas.
- Persistent agent checkpoints (not only in-process memory) before multi-step resume use cases.

## Suggested service sizing for MVP

- FastAPI: 1 container, small baseline CPU/memory.
- PostgreSQL: 1 container, persistent volume and migrations.
- Streamlit: 1 container or local process.
- Agent runner: same process at first; split later when concurrency demands it.
- Dataset: tens/hundreds of labeled synthetic incidents, with normal background traffic.

## Budget model

Software can be entirely open source. Cloud LLM costs are variable: sum all input/output tokens over *all* agent calls and multiply by your provider's current per-token rates. Add costs for third-party intelligence APIs, observability hosting and infrastructure separately.
