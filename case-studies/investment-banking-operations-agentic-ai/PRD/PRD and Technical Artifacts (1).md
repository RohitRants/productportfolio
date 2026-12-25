# PRD and Technical Artifacts

This folder contains the product requirements and a set of reference artifacts for the **equities post-trade exception triage and messaging assistant**. The MVP covers settlement fails and trade-confirmation mismatches. Start with the [case-study overview](../README.md) for the product narrative and confirmed decision boundaries.

## Reading order

1. [Product requirements document](./PRD_%20Equities%20Post-Trade%20Exception%20Triage%20and%20Messaging%20Assistant.md) — target users, simulated/manual intake, eligibility, triage and rules-based evidence scoring, analyst checkpoints, KPIs, urgency and SLA policies, escalation ownership, notification templates, and dispatch-error handling.
2. [End-to-end agent architecture/workflow diagram](./post-trade-agent-architecture-workflow.png) ([editable Mermaid source](./post-trade-agent-architecture-workflow.mmd)) — sequential triage roles, deterministic policy services, human checkpoints, simulated SLA/outbox path, and future authoritative-closure dependency.
3. [SLA breach and escalation sequence](./sla-breach-escalation-sequence.png) ([Mermaid source](./sla-breach-escalation-sequence.mmd)) — the analyst-to-team-lead-to-Operations-Duty-Manager escalation lifecycle, with priority changes represented separately from SLA status.
4. [Durable notification outbox architecture](./Durable%20Notification%20Outbox%20%E2%80%94%20Technical%20Architecture.md) — transaction boundary, per-recipient/channel delivery, retries, fallback, recovery, audit, and production considerations. The associated [architecture diagram](./durable-outbox-architecture.png) has an editable [Mermaid source](./durable-outbox-architecture.mmd).
5. [PostgreSQL reference schema](./durable-outbox-schema.sql) — example tables and constraints for SLA milestones, notification events, channel deliveries, attempt history, and offline-contingency flags.
6. [Simulated Python outbox worker](./outbox_worker.py) — Python 3 and psycopg 3 worker example, with [setup and behavior notes](./Durable%20outbox%20worker%20%28simulated%20MVP%29.md), [requirements](./requirements.txt), and [retry/idempotency tests](./test_retry_policy.py).

## Current implementation boundary

The worker and channel adapters are **simulated only**. No real workbench or email messages are sent, and there is no live bank-system integration. The worker demonstrates outbox polling, lease renewal and recovery, fixed retry timing, stable delivery keys, attempt logging, immediate secure-email fallback after workbench failure, and durable offline-contingency markers. Delivery is at-least-once; exactly-once email is not promised. The tests cover retry timing and deterministic delivery-key behavior; PostgreSQL integration, concurrent-worker, and crash-recovery tests have not been run.

The end-to-end architecture/workflow diagram describes the proposed case-triage agent, while the sequence diagram and outbox design cover **SLA notification and escalation**. This folder still does not contain a runnable synthetic case-triage prototype or an operations-reviewed evaluation dataset/results. Do not present the diagrams as implemented software or the notification worker as the full agent or as a production-ready dispatcher.

## Production validation still required

Before an operational pilot, validate evidence sources and freshness, authoritative closure evidence, cutoff and staffed-operations calendars, exposure/client-impact thresholds, cause taxonomy and scoring rubric, next-step eligibility, and escalation ownership for each exception type. Production deployment would also require institution-approved data and channel integrations, security and records review, identity/template controls, monitoring, resilience and recovery testing, and operational runbooks. The PRD's priority thresholds and score bands are illustrative demo policy, not validated institutional standards.
