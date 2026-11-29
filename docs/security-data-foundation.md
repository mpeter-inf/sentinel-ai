# Security Data Foundation

## Scope and architecture

Synthetic JSONL -> FastAPI -> Pydantic validation -> SQLAlchemy -> PostgreSQL. Alembic owns schema creation; Compose starts database, one-shot migration, then API. The existing health endpoint remains process-only. Readiness queries the event table and returns 503 if unavailable. No LLM, detection, production telemetry or autonomous response is included.

## API contract

| Method | Path | Result |
|---|---|---|
| GET | /health | 200 process liveness |
| GET | /ready | 200 or 503 database/schema availability |
| POST | /api/v1/events | 201 event, 409 duplicate ID, 422 invalid input |
| GET | /api/v1/events | 200 list, category filter, limit 1–100, offset 0–10000 |
| GET | /api/v1/events/{event_id} | 200 event or 404 |

Event IDs are UUIDs; timestamps require timezone and normalize to UTC. Category is authentication, network or endpoint. Outcomes are success, failure or unknown. Payload is stored as JSON, with indexed category and fixed-width UTC timestamp string for stable ordering. Future migrations may introduce native timestamp and UUID columns. Offset pagination is bounded but not snapshot-consistent during concurrent writes.

## Dataset

Run `uv run --locked python -m sentinel_ai.synthetic data/synthetic` to reproduce 19 events in five scenarios. Ground truth is separate from ingestion payloads and maps scenario IDs to event IDs and labels. The dataset is a smoke fixture, not a statistically valid benchmark; network and endpoint scenarios have intentionally limited features. Do not expose labels to future investigation agents. Use only reserved documentation IPs and synthetic identities.

## Security and operational boundaries

Local-only published ports; API has no authentication or TLS and must not be exposed externally. Treat message strings as untrusted data. Parameterized ORM queries, bounded fields and pagination, no arbitrary SQL endpoint. Database credentials come from environment; never log them or commit them. The local database role owns the schema for migration convenience; separate migration and runtime roles before production. No retention, request-size limit, rate limiting, or tenant isolation yet. Readiness checks table accessibility, not exact Alembic revision. Container runs non-root with read-only filesystem; PostgreSQL requires writable persistent storage.

## Quality gates

Preserve exact existing job names: quality (ubuntu-latest), quality (windows-latest), container, audit, secrets. Unit tests use mocks and do not require PostgreSQL; container job runs real PostgreSQL integration tests after migrations. Existing audit workflow exports runtime dependencies from the updated lockfile. Existing Gitleaks workflow remains unchanged. Unit coverage threshold remains 85%. Integration tests insert unique records into a disposable database.

## Acceptance criteria

- [ ] Clean conflict-checked feature branch and updated lockfile
- [ ] All unit checks and real PostgreSQL integration tests pass
- [ ] Migration succeeds on fresh database; readiness and liveness verified
- [ ] Valid event persisted and retrieved; duplicate and invalid input rejected
- [ ] Dataset reproducible and labels separate
- [ ] All five required GitHub checks pass; PR merged without bypass

## References

- https://docs.pydantic.dev/latest/
- https://docs.sqlalchemy.org/en/20/
- https://alembic.sqlalchemy.org/
- https://www.psycopg.org/psycopg3/docs/
- https://fastapi.tiangolo.com/
- https://docs.docker.com/compose/
