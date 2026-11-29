# Security Tooling and Detection Engine

Local, deterministic, read-only investigation foundation. No LLM, external network calls, response actions, schema changes or new dependencies.

## Rules

Five failed logins within an inclusive five-minute window, same source IP, host and username: brute force (ATT&CK T1110.001). Five failures across at least five distinct usernames, same source IP and host: possible password spraying (T1110.003). Five successful network events from the same source and host: network burst heuristic, no ATT&CK mapping because the existing schema lacks destination, port and protocol. These are indicators, not proof of compromise. Only the first qualifying window per rule/group is reported. Overlapping findings are possible. Missing context or unknown outcomes yield inconclusive when no rule fires; otherwise no hit means likely benign, not verified safe.

## Investigation contract

SearchRequest validates timezone, order and row limit. InvestigationTools uses SQLAlchemy SELECT/get, returns validated events, and tracks retrieved IDs per instance. Instantiate per investigation, with a dedicated session. Evidence validation checks membership and uniqueness, not semantic entailment. Database credentials still have write access; enforce a dedicated SELECT-only role before production use. Never pass arbitrary SQL or raw messages as instructions. The tool is a Python interface, not a new public API. Incident IDs are deterministic; findings are not persisted.

## Evaluation

Run `uv run --locked python -m sentinel_ai.baseline data/synthetic/events.jsonl data/synthetic/ground_truth.json`. Scenario boundaries are provided by ground truth only for offline evaluation; labels are not passed into detection. The five original fixtures are development examples, not held-out validation. Password spray is covered by a separate unit fixture. No generalization or production accuracy claims.

## References

- https://attack.mitre.org/techniques/T1110/001/
- https://attack.mitre.org/techniques/T1110/003/

## CI

Existing quality jobs discover unit tests and container job discovers integration tests automatically. Keep CI job names and security workflow unchanged. No migration or dependency update is needed.
