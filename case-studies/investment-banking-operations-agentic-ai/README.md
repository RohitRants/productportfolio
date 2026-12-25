# Agentic AI for Investment-Banking Post-Trade Operations

**Interview case study | Product requirements and notification-control prototype artifacts | Not a production system**

## Product in one minute

Post-trade operations teams investigate settlement fails and trade-confirmation mismatches across fragmented evidence and deadlines. This use case proposes an agent-assisted workflow that validates intake, assembles and compares evidence, triages urgency, recommends next steps, drafts internal or external messages, and tracks escalation toward verified resolution.

The intended outcome is faster **time to verified resolution**, with lower analyst active handling time and no weakening of operational controls. The agent supports investigation and coordination; it is not authorized to execute settlement or change books and records.

## MVP boundary and decisions

The MVP is equities-only and covers two exception categories: settlement fails and trade-confirmation mismatches. Cases are created manually or loaded from a simulated file. It does not connect to production trading, settlement, matching, reference-data, identity, workbench, or email systems.

The proposed case record requires a trade/reference ID, exception category, security identifier, counterparty, quantity, trade date, intended settlement date, current status, and detected/received timestamp. Missing or conflicting information is surfaced for analyst review rather than silently inferred.

The workflow uses deterministic checks for eligibility, required fields, explicit field comparisons, and configured cutoff calculations. AI may summarize the visible evidence, suggest a supported cause and next step, and draft text. The displayed confidence value is a provisional rules-based evidence-quality score—not a model probability—and its equal-weight rubric and bands require validation.

### Human authority and hard controls

1. The analyst confirms or corrects the proposed classification, priority, and next step before normal case progression.
2. For every outbound message, the analyst selects the recipient and channel, reviews the draft, and explicitly approves it. The MVP does not send real messages.
3. The agent never changes trade records, settlement instructions, or funds. A message sent, recommendation made, or analyst note does not prove resolution; closure requires an authoritative operational status.
4. Every recommendation, supporting evidence reference, analyst decision, message revision and approval, escalation, and status change must be auditable. Control failures are hard guardrails, not trade-offs against speed or automation.

### Urgency, SLA, and notification policy

Cutoff proximity is the primary urgency signal. Validated exposure or client-impact signals may raise priority, but do not lower it. The PRD's P1–P4 thresholds and staffed-minute acknowledgement/review targets are **illustrative, configurable demo policy**; they are not validated bank, market, or settlement-utility SLAs. Priority can rise automatically under the configured rules; a downgrade requires analyst confirmation and a recorded reason.

The workbench is authoritative for notifications and explicit acknowledgement. Secure enterprise email is a secondary, minimal-metadata alert channel; half-time reminders are workbench-only. In the demonstrator, email is simulated. A delivery failure does not pause or reset SLA clocks and is not acknowledgement. Workbench unavailability invokes the existing offline contingency while email remains alert-only; exhaustion of both approved channels also invokes contingency. The Operations Duty Manager is the last automated escalation recipient.

## How success is measured

The primary outcome is **time to verified resolution**, measured from detected/received time to authoritative closure and reported separately for settlement fails and confirmation mismatches. Supporting metrics are analyst active handling time and straight-through resolution (STP) rate. STP permits the required analyst triage confirmation and per-message approval; it excludes additional manual investigation or rework. The eligible-case denominator and manual-review exclusions must be reported explicitly.

Classification/routing quality, material message-edit rate, manual-review/override rate, backlog and aged-break rate, and cutoff/settlement outcomes diagnose whether improvements are real. Establish a comparable baseline before setting numerical targets. Unauthorized outbound messages, autonomous operational changes, and incomplete audit trails are hard guardrails.

## Artifacts

- [Full PRD](./PRD/PRD_%20Equities%20Post-Trade%20Exception%20Triage%20and%20Messaging%20Assistant.md) — users, intake and eligibility, triage, evidence-quality scoring, approval, metrics, urgency bands, missed-SLA escalation, notification templates, and dispatch-failure handling.
- [End-to-end agent architecture/workflow diagram](./PRD/post-trade-agent-architecture-workflow.png) ([editable Mermaid source](./PRD/post-trade-agent-architecture-workflow.mmd)) — the sequential triage path, two analyst checkpoints, independent SLA notifications, and future closure-source dependency.
- [SLA breach and escalation sequence diagram](./PRD/sla-breach-escalation-sequence.png) ([editable Mermaid source](./PRD/sla-breach-escalation-sequence.mmd)).
- [Durable notification outbox architecture](./PRD/Durable%20Notification%20Outbox%20%E2%80%94%20Technical%20Architecture.md) and [architecture diagram](./PRD/durable-outbox-architecture.png) ([editable Mermaid source](./PRD/durable-outbox-architecture.mmd)).
- [PostgreSQL reference schema](./PRD/durable-outbox-schema.sql).
- [Simulated Python outbox worker](./PRD/outbox_worker.py), [worker instructions](./PRD/Durable%20outbox%20worker%20%28simulated%20MVP%29.md), [dependencies](./PRD/requirements.txt), and [retry/idempotency tests](./PRD/test_retry_policy.py).

The worker and dispatch previews are simulated-only; the worker has no real workbench or email adapter. The reference outbox is notification infrastructure, not the end-to-end triage agent or an approval engine.

## What remains before a credible end-to-end demonstration or operational pilot

The repository now documents product rules, an end-to-end architecture/workflow diagram, and a notification/outbox reference implementation. It does not yet provide a runnable end-to-end case-triage prototype or a reviewed evaluation dataset and results. Those are the next demonstrator artifacts; they should use synthetic cases and make the approval checkpoints visible.

Before any operational pilot, validate the evidence sources and freshness rules, authoritative closure source, cutoff calendar and staffed-operations calendar, exposure/client-impact thresholds, triage cause taxonomy and score bands, permitted next-step catalogue, escalation ownership by exception type, and baseline data. Production use would also require institution-approved integrations, security and records review, resilience testing, monitoring, and operational runbooks. No production integration or outcome claim is made here.

## Interview framing

The product judgment is to automate evidence organization and coordination while keeping consequential decisions with accountable operations staff. The key trade-off is reducing repetitive investigation and communication effort without confusing model confidence with certainty, notification delivery with acknowledgement, or a message with verified settlement resolution. The case is successful only if a measured pilot improves resolution and handling outcomes while all control guardrails hold.
