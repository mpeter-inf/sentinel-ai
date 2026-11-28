# Initial GitHub Issues backlog

Create issues using the GitHub UI or CLI after the repository exists. Use labels like `phase:0`, `phase:1`, `type:feature`, `type:security`, `type:docs` and `type:evaluation` (create labels first).

| # | Proposed issue | Phase | Definition of done |
|---|---|---|---|
| 1 | Bootstrap Python project and CI | 0 | Dependency lockfile, Ruff and pytest CI |
| 2 | Define event, evidence and report schemas | 1 | Schemas with invalid-input tests |
| 3 | Generate deterministic synthetic security scenarios | 1 | Fixtures with ground-truth manifest |
| 4 | Implement event ingestion REST API | 1 | Valid/invalid ingestion contract tests |
| 5 | Set up PostgreSQL models and migrations | 1 | Reproducible local persistence |
| 6 | Add read-only log search tool | 2 | Validated bounded queries and authorization tests |
| 7 | Build LangGraph investigative loop | 2 | State, stop conditions and checkpoint tests |
| 8 | Implement evidence-grounded reports | 2 | No unsupported evidence references |
| 9 | Build Streamlit dashboard | 3 | Replay incident and inspect evidence |
| 10 | Design evaluation holdout dataset | 4 | Labeled, versioned benchmark |
| 11 | Implement rule-based baseline and comparative eval | 4 | Metric report and error analysis |
| 12 | Add threat-model and prompt-injection tests | 4 | Security negative tests pass |
| 13 | Publish architecture diagrams and demo | 5 | Reproducible quickstart and video |
| 14 | Plan Wazuh/OpenSearch read-only integration | 6+ | Adapter interface and hardware plan |
