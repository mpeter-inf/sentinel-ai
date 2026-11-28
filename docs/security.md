# Security model and operating conditions

## Operating policy

SentinelAI is a **defensive investigation lab**. It only ingests data from controlled synthetic fixtures or sources for which the operator has explicit authorization. The MVP cannot make changes to external systems.

## Main threats

| Threat | Control | Verification |
|---|---|---|
| Prompt injection inside log text | Treat logs as data; tool permissions outside the LLM | Adversarial log fixtures |
| Arbitrary tool invocation | Tool allowlist and strict Pydantic input schemas | Negative tests |
| Exfiltration of secrets or personal data | Synthetic data, redaction and outbound network limits | Canary/token leak tests |
| Memory poisoning | Provenance labels and review before long-term memory writes | Malicious knowledge fixtures |
| Unbounded agent loop | Max steps, wall-clock deadline, cost/token budget | Stress tests |
| Hallucinated evidence | Check all referenced IDs against actual evidence store | Grounding tests |
| Unauthorized exposure of services | Localhost binding; authentication before network access | Port and access tests |
| Dangerous incident-response execution | No mutating tools in MVP; approval + policy later | Authorization tests |
| Supply-chain compromise | Dependency lockfile, secret scanning, CI security checks | CI checks |

## Privacy and retention

Document data retention periods, deletions and any data transfers to model providers. Do not store private or production logs in a public repository. Do not include real credentials in `.env.example`.

## Change control

Any later remediation feature needs action allowlists, independent authorization, detailed audit logging, dry-run support and human approval for potentially disruptive changes.
