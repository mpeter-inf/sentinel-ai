# Development foundation (Package 01)

## Quickstart (Windows)

Install Git, uv and optionally Docker Desktop (Linux containers). Use `uv python install 3.12`, then `uv sync --locked`. If the lockfile is not yet present, generate it with `uv lock` and review and commit it before using locked commands.

Run `uv run --locked uvicorn sentinel_ai.api.main:app --host 127.0.0.1 --port 8000`. Open http://127.0.0.1:8000/docs or query `/health`. This endpoint checks process liveness only. No database, LLM or secrets are needed.

## Quality gates

Run `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, `uv run --locked mypy src tests`, and `uv run --locked pytest`. Install local hooks using `uv run --locked pre-commit install`. Coverage threshold: 85% of the current package, not a security guarantee.

## Container

Run `docker compose up --build -d --wait`, then `Invoke-RestMethod http://127.0.0.1:8000/health`. Stop with `docker compose down`. The container uses a non-root user, a read-only root filesystem and loopback-only port publication. Docker Desktop requires a supported virtualization backend; no WSL shell is required.

## Security

CI audits locked runtime dependencies using pip-audit and scans Git history using Gitleaks. Findings fail the job; investigate and remediate rather than suppressing them. Development dependencies are not covered by the runtime audit. Never commit secrets. Existing `.gitignore` must exclude `.venv`, `.env` and tool caches. GitHub Actions use read-only permissions; version tags are not immutable SHA pins and should be hardened before production use. Container base images use version tags, not digests.

## Scope and completion

This package adds a liveness API and engineering gates only. Event ingestion, database, LangGraph and incident analysis remain future work. Completion requires a reviewed lockfile, passing local tests, Windows/Linux CI, security checks and container smoke test. Keep the original bootstrap documentation and link to this page from README after review.

## References

- https://docs.astral.sh/uv/
- https://docs.astral.sh/ruff/
- https://mypy.readthedocs.io/
- https://docs.pytest.org/
- https://fastapi.tiangolo.com/
- https://docs.docker.com/compose/
- https://github.com/gitleaks/gitleaks
- https://github.com/pypa/pip-audit
- https://pre-commit.com/
