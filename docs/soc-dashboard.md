# SOC dashboard

Local analyst console at http://127.0.0.1:8080. React, TypeScript, Vite, Tailwind, local shadcn-style primitives, TanStack Query, React Router, Recharts and Zod. No external provider keys required.

## API

Existing event and investigation endpoints are unchanged. GET /api/v1/dashboard/overview returns event count, report count and classification counts. GET /api/v1/dashboard/history accepts limit (1–100), offset (0–10000) and optional classification. UUID ordering is stable but not chronological. Existing reports have no creation timestamp or analyst lifecycle. Incident management is read-only review, not assignment or closure. Evidence messages are rendered as text, never HTML. Evaluation is a static snapshot of the five successful Package 04 mock regression cases; regenerate using the agent_eval CLI and review before replacing it.

## Security boundary

Local development only. Loopback ports, same-origin proxy, no permissive CORS, bounded pagination, existing scope limits, CSP and no automated response. The existing direct API is unauthenticated; proxy headers are not authentication. No production deployment, RBAC, rate limiting, isolated database identity or hard deadlines. Do not expose these ports remotely. Frontend audit fails on high/critical findings; review moderate findings too. Local primitives are shadcn-style, not official generated shadcn components.

## Testing

Run npm ci, npm run build, npm test, npm audit --audit-level=high in frontend. With Compose running, run npx playwright install chromium and npm run e2e. Python tests retain the existing 85% threshold. Browser smoke test covers overview and history, not every workflow. Manually verify investigation, evidence, filters, error states and persisted report retrieval. No migration is required.
