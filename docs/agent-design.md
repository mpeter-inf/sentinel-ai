# Agent design

Use one LangGraph state machine: intake → triage → investigate → validate → report or replan. State includes incident ID, hypotheses, retrieved evidence IDs, step count, token budget and termination reason.

Tools: search_events (bounded time range and row limit), get_event (stable ID), get_host_context (synthetic metadata), get_incident_timeline (incident ID). Enforce typed inputs, read-only database credentials, parameterized queries, timeouts and a tool allowlist outside the model. Treat all returned text as untrusted data.

Reports include classification (suspicious, likely benign, inconclusive), findings with retrieved evidence IDs, contradictory evidence, uncertainty and manual follow-up. Reject unknown IDs; ID validity alone does not establish semantic support. Stop safely on budget exhaustion or provider failure. No active response or arbitrary network access.
