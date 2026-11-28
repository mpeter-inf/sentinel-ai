# Architecture decisions (ADRs)

## ADR-001: Read-only security analysis for MVP

**Status:** Accepted for planning  
**Reason:** Demonstrate investigation quality without risk of disruptive actions.  
**Trade-off:** No real remediation in the initial release.

## ADR-002: Single agent before multi-agent

**Status:** Accepted for planning  
**Reason:** Lower complexity and measurable baseline.  
**Trade-off:** Specialized agents are deferred until justified by evaluation.

## ADR-003: PostgreSQL before SIEM infrastructure

**Status:** Accepted for planning  
**Reason:** Reproducible, modest hardware needs.  
**Trade-off:** Less realistic log-query semantics until Wazuh integration.

## ADR-004: Provider-agnostic model adapter

**Status:** Proposed  
**Reason:** Compare hosted and local models without coupling architecture to one provider.

## ADR-005: Evidence-based reports

**Status:** Accepted for planning  
**Reason:** Security findings must be explainable and auditable; unknowns must be explicit.
