# Agentic AI Core

## Architecture and trust boundary

```mermaid
flowchart TD
  A[Validated scope] --> B[LangGraph planner]
  B --> C[Allowlisted search]
  C --> D[Evidence critic]
  D --> B
  B --> E[Deterministic detection and report]
  E --> F[Separate persistence transaction]
```

The planner receives counts and attempt numbers only, never raw telemetry, credentials,
SQL, host names or messages. The model can request search or finish; it cannot supply
query arguments. Search uses the original validated scope. The deterministic detector
owns classification and findings. Evidence identifiers must belong to retrieved events.
No arbitrary model-generated claims are accepted. This is a deliberately constrained
agent, not a general-purpose SOC analyst. Replanning repeats the same scoped search.

Limits: 24 hours, 100 events, two searches, at most three provider decisions, 64 output
tokens per provider call, five-second HTTP timeout and cooperative 20-second run budget.
HTTP timeouts are not hard wall-clock cancellation; database statement timeout is three
seconds. No automatic containment or response. The API is local-development only and
has no authentication or rate limiting. Do not expose it to untrusted networks.

## Database

Migration 0002 creates investigation_runs and a NOLOGIN role with SELECT on security_events.
The migration account needs CREATE ROLE privileges. Role names are cluster-wide; use a
fresh dedicated development cluster or review existing roles before migrating. Search runs
in a read-only transaction with SET LOCAL ROLE; persistence uses a separate transaction.
The existing application account remains privileged: this is not process-level isolation.
Do not downgrade a shared cluster without reviewing role dependencies.

## Providers

Default: mock, no network or keys. For a host-run API, set SENTINEL_LLM_PROVIDER to openai
or ollama and SENTINEL_LLM_MODEL to a compatible chat model. OpenAI also requires
OPENAI_API_KEY in the process environment. Ollama uses localhost:11434. Compose defaults
to mock; host Ollama is not reachable through container localhost. No keys belong in Git.
Only use OpenAI models supporting the chat completions max_tokens parameter.

## API and evaluation

POST /api/v1/investigations with start/end ISO timestamps and optional limit (max 100).
GET /api/v1/investigations/{run_id} retrieves the persisted report. Traces contain node
names, not raw prompts. Reports include retrieved evidence IDs and deterministic findings.
Run `uv run --locked python -m sentinel_ai.agent_eval` from the repository root.
This compares the mock workflow against the same five development fixtures, not an
independent benchmark or evidence of LLM improvement.

## Validation

Existing CI job names and workflows remain unchanged; the new unit tests and integration
marker are automatically collected. No external model keys are needed. Run the full
existing quality gates and integration tests before merging. Coverage must remain >=85%.
