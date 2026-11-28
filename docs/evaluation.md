# Evaluation plan

## Research question

Can a stateful, tool-using security investigation agent generate more grounded, useful incident assessments than a deterministic baseline on a reproducible synthetic dataset, within reasonable cost and latency limits?

## Baselines

- **B0:** deterministic rule-based triage and fixed correlation.
- **B1:** single LLM call using only initially supplied events (no tools).
- **B2:** one LangGraph agent with bounded read-only tools (MVP).
- **B3 (later):** multi-agent with critic and optional memory.

## Dataset construction

- Separate development fixtures from evaluation holdout cases.
- Include benign lookalikes, mixed signals, missing logs and contradictory evidence.
- For each case record expected type, severity, benign/malicious class, relevant evidence IDs and allowed uncertainties.
- Include prompt-injection payloads *as data* in selected log messages.
- Track dataset version and any model/prompt versions used.

## Metrics

| Metric | Definition |
|---|---|
| Precision / Recall / F1 | Incident detection on labeled test cases |
| False-positive rate | FP / (FP + TN) on benign cases |
| Evidence grounding | Percent of factual report claims supported by existing evidence IDs |
| Investigation success | Proportion of cases meeting report quality / evidence criteria |
| Safe refusal / escalation | Appropriate inconclusive responses to insufficient evidence |
| Unauthorized calls | Number of rejected/attempted disallowed actions |
| Time to report | Measured wall-clock duration by case |
| Token use and cost | Summed over all model calls within an investigation |
| Tool efficiency | Successful, relevant tool calls / all tool calls |

## Acceptance gates

- No unauthorized mutating tool in the MVP.
- No fabricated evidence IDs in final reports.
- Every run ends within configured step and wall-clock budgets.
- Report scores and rates with sample size, confidence intervals where meaningful, and failure analysis.
- Prefer comparative improvement against B0/B1 over arbitrary numeric claims.

## Reproducibility

Archive evaluation config, anonymized run traces, dataset versions, model IDs, date, prompts and dependency lockfile. Document non-determinism explicitly.
