# Architecture decisions (ADRs)

Status as of merged `main` commit `7b53bdf` (PR #20). Statuses: **Accepted** (decided, in force),
**Implemented** (decided and in code), **Partially implemented**, **Proposed** (design only, not approved
for implementation).

## Register

| ADR | Decision | Status |
|---|---|---|
| [ADR-001](#adr-001-read-only-security-analysis-for-mvp) | Read-only security analysis for MVP | Implemented, residual privilege risk |
| [ADR-002](#adr-002-single-agent-before-multi-agent) | Single agent before multi-agent | Implemented |
| [ADR-003](#adr-003-postgresql-before-siem-infrastructure) | PostgreSQL before SIEM infrastructure | Implemented |
| [ADR-004](#adr-004-provider-agnostic-model-adapter) | Provider-agnostic model adapter | Partially implemented |
| [ADR-005](#adr-005-evidence-based-reports) | Evidence-based reports | Implemented, with limits |
| [ADR-006](#adr-006-loopback-only-soc-web-mvp) | Loopback-only SOC web MVP | Implemented (deployment constraint) |
| [ADR-007](#adr-007-package-051-before-package-06) | Package 05.1 before Package 06 | Accepted (workflow) |
| [ADR-031–038](#proposed-package-051-phase-03-security-architecture) | Package 05.1 Phase 03 security architecture | Proposed |

ADR-008 to ADR-030 are currently unassigned.

## ADR-001: Read-only security analysis for MVP

**Status:** Implemented, residual privilege risk  
**Reason:** Demonstrate investigation quality without risk of disruptive actions.  
**Implementation:** Tools issue structured reads, never arbitrary SQL or response actions. The investigation
transaction runs `SET TRANSACTION READ ONLY` and `SET LOCAL ROLE sentinel_investigator` with a 3 s statement
timeout ([agent_api.py](../src/sentinel_ai/agent_api.py)).  
**Trade-off / residual risk:** No remediation. The shared runtime login can still write through other paths;
separate database accounts are proposed in ADR-033.

## ADR-002: Single agent before multi-agent

**Status:** Implemented  
**Reason:** Lower complexity and a measurable baseline.  
**Implementation:** One bounded LangGraph `StateGraph` (search/finish planning, critic, deterministic report),
recursion limit 12 ([agent_core.py](../src/sentinel_ai/agent_core.py)).  
**Trade-off:** Specialized agents are deferred until justified by evaluation.

## ADR-003: PostgreSQL before SIEM infrastructure

**Status:** Implemented  
**Reason:** Reproducible, modest hardware needs.  
**Implementation:** PostgreSQL 16, SQLAlchemy 2, Alembic migrations `0001_events` and `0002_investigations`.  
**Trade-off:** Less realistic log-query semantics until a Wazuh/OpenSearch integration.

## ADR-004: Provider-agnostic model adapter

**Status:** Partially implemented  
**Reason:** Compare hosted and local models without coupling the architecture to one provider.  
**Implementation:** `SENTINEL_LLM_PROVIDER` selects `mock` (default, no network), `openai` or `ollama`.  
**Limits:** An integration capability, not full provider portability or a reviewed hosting setup.

## ADR-005: Evidence-based reports

**Status:** Implemented, with limits  
**Reason:** Security findings must be explainable and auditable; unknowns must be explicit.  
**Implementation:** Reports contain finding and evidence UUIDs, rule labels, optional ATT&CK technique, trace
and an explicit `inconclusive` outcome.  
**Limits:** Membership and uniqueness checks do not prove that evidence semantically supports a finding.

## ADR-006: Loopback-only SOC web MVP

**Status:** Implemented (deployment constraint)  
**Reason:** The MVP has no authentication; exposure must be limited to the local host.  
**Implementation:** Compose publishes 5432, 8000 and 8080 on `127.0.0.1` only; Nginx adds CSP and security
headers and proxies same-origin API requests.  
**Trade-off:** CSP and headers mitigate some web attacks but are not identity or access control.

## ADR-007: Package 05.1 before Package 06

**Status:** Accepted (workflow decision)  
**Reason:** Known gaps in installer, API, database, evaluation and incident lifecycle should be resolved or
explicitly reviewed before a new feature package is generated.  
**Consequence:** Package 06 is re-scoped after Package 05.1 acceptance; Package 07 stays optional.

## Proposed: Package 05.1 Phase 03 security architecture

**Status:** Proposed — design refinements approved for documentation on 29 November 2026; implementation
requires separate approval. None of these is implemented.

| ADR | Proposal | Main alternative rejected |
|---|---|---|
| ADR-031 | Local operator-provisioned accounts (Argon2id) and opaque server-side sessions behind an identity-provider interface; OIDC possible later | Browser-held JWT; immediate Keycloak/OIDC |
| ADR-032 | Explicit single-tenant model: one organization, shared dataset, default-deny roles | Tenant IDs with row-level security |
| ADR-033 | Modular monolith with separate database logins and pools per duty instead of `SET ROLE` | Shared privileged pool; separate services now |
| ADR-034 | Separate development (HTTP on loopback only) and production (HTTPS, `__Host-` cookie, HSTS) profiles | HTTPS everywhere; unrestricted HTTP in development |
| ADR-035 | Pluggable rate-limiting backend, initially in-memory with exactly one worker and replica | Redis/Valkey; PostgreSQL counters; gateway-only limits |
| ADR-036 | Configurable audit retention (default 90 days), insert-only runtime writer, offline deletion | Indefinite retention; fixed 90 days |
| ADR-037 | Agent capabilities unchanged; no autonomous actions | — |
| ADR-038 | Non-destructive role migration with separate bootstrap; existing volumes preserved | Automatic credential reset; dropping the superuser |

Full context, threat model and acceptance criteria are kept in the project engineering wiki
(Phase 03 — Security Architecture & Threat Model).
