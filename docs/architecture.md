# Architecture and design

```mermaid
flowchart LR
    subgraph Untrusted[Untrusted Data Boundary]
      A[Synthetic or approved logs]
    end
    A --> B[Ingestion schema + sanitization]
    B --> C[(Event Store / PostgreSQL)]
    U[Analyst / Streamlit] --> API[FastAPI]
    API --> S[LangGraph State + Checkpoints]
    S --> P[Investigation Planner]
    P --> T[Read-only Tool Gateway]
    T --> C
    T --> K[Versioned ATT&CK reference data]
    T --> S
    S --> V[Evidence / Schema Validator]
    V -->|Gaps and budget available| P
    V -->|Conclusive / inconclusive / exhausted| R[Structured Incident Report]
    R --> U
    S --> O[Traces / Audit Events]
```

## Trust boundaries

1. **Untrusted input:** events, log messages, threat-intelligence descriptions, retrieved text.
2. **Tool authorization:** explicitly approved read-only endpoints, normalized parameters, bounded query sizes.
3. **Model output:** untrusted proposals that require Pydantic schema and policy validation.
4. **Storage:** events and evidence immutable or append-only where practical; checkpoint secrets protected.
5. **UI:** authenticated before network exposure; output escaped and export sanitized.

## Key data entities

- `SecurityEvent`: event ID, timestamp UTC, host ID, event type, source, normalized attributes, raw-reference ID.
- `Incident`: incident ID, scope, status, severity, created/updated timestamps.
- `Evidence`: ID, event IDs, query/provenance, immutable content hash, collected timestamp.
- `Investigation`: thread/case ID, hypotheses, tool calls, step count, termination reason.
- `IncidentReport`: findings, evidence IDs, confidence as uncalibrated assessment, alternatives, unknowns, recommendations.

## Agent graph MVP

`START -> triage -> select_tool -> search -> validate_evidence -> (select_tool | report) -> END`

Stop on sufficient evidence, inconclusive outcome, max iterations, timeout, or cost budget. Never assume an unverified IOC indicates a confirmed compromise.

## Future integrations

- Wazuh / OpenSearch adapter behind a read-only querying interface.
- STIX / MITRE ATT&CK mapping with versioning and provenance.
- Specialized Triage, Investigation and Critic agents once the single-agent baseline is measured.
