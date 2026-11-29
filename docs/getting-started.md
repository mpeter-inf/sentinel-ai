# Getting started

SentinelAI runs locally with Docker Compose; see the [README quickstart](../README.md#quickstart).
Install Git, uv, Docker with Compose and, for frontend work, Node 22. The default LLM provider is `mock`,
so no API keys are needed; to try `openai` or `ollama`, see [Agentic AI core](agentic-ai-core.md).

Keep credentials outside Git and all ports on `127.0.0.1`: the API has no authentication yet.
Use synthetic data only, and do not send real incident data to an external provider without authorization
and privacy review. Package-specific setup and tests are described in
[Development foundation](development-foundation.md), [Security data foundation](security-data-foundation.md)
and [SOC dashboard](soc-dashboard.md).
