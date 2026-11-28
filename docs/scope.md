# Project scope and MVP acceptance criteria

## Primary user

A security analyst investigates anomalies in a local test lab.

## MVP scenario

An analyst submits a case with synthetic events. The investigation agent can retrieve additional log context through a constrained API, classify the case, reference specific evidence IDs and produce a structured report. It can decide that evidence is insufficient and stop/escalate instead of guessing.

## In scope

- Synthetic Windows/Linux-style authentication, host and network events
- Read-only search and correlation
- Bounded, stateful investigation with transparent tool calls
- Schema-validated report containing event IDs, alternative explanation and uncertainty
- A deterministic non-agent baseline and automated evaluation
- Local dashboard and documentation

## Out of scope

- Scanning internet targets or running exploits
- Live containment and modification of endpoints
- Host admin credentials or arbitrary shell commands
- Customer/prod log data without a separate authorization/privacy assessment
- Claims of production-ready threat detection or guaranteed forensic certainty

## Acceptance criteria (measurable)

- [ ] Start the development environment from documented steps.
- [ ] Ingest valid synthetic events and reject invalid payloads with clear errors.
- [ ] Handle at least 3 attack-like cases and 3 benign lookalikes in a holdout set.
- [ ] Every factual claim in a report maps to an existing evidence ID.
- [ ] Invalid/unauthorized tool calls are blocked; no mutating agent tools exist.
- [ ] Investigation terminates on success, insufficient evidence, timeout or budget.
- [ ] Evaluation script produces a machine-readable summary and baseline comparison.
- [ ] Re-running a fixed test set uses recorded configuration, model version and seeds where feasible.
