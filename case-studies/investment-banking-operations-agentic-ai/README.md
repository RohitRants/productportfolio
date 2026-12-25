# Agentic AI for Investment-Banking Post-Trade Operations

**Interview case study | Product requirements and notification-control prototype artifacts | Not a production system**

## Executive summary

The proposed case study is an **agentic AI workflow for post-trade exception triage and messaging resolution**, initially focused on **settlement fails** and **trade-confirmation mismatches**.

The product opportunity is to reduce the manual effort and time needed to investigate, prioritize, route, and coordinate resolution of operational breaks—while retaining appropriate human control over consequential actions. The system should help operations teams move from detection to verified resolution; it should not be framed as an autonomous system that changes trade records, settlement instructions, or funds without authorization.

This is a strong fit for the portfolio because it builds on the repo’s consistent themes—narrow scope, named human accountability, explicit guardrails, and measurable outcomes—while representing your stated expertise in **investment-banking operations and risk management**, rather than the current technology/vendor-risk case.

## Product in one minute

Post-trade operations teams investigate settlement fails and trade-confirmation mismatches across fragmented evidence and deadlines. This use case proposes an agent-assisted workflow that validates intake, assembles and compares evidence, triages urgency, recommends next steps, drafts internal or external messages, and tracks escalation toward verified resolution.

The intended outcome is faster **time to verified resolution**, with lower analyst active handling time and no weakening of operational controls. The agent supports investigation and coordination; it is not authorized to execute settlement or change books and records.

## MVP boundary and decisions

The MVP is equities-only and covers two exception categories: **settlement fails and trade-confirmation mismatches**. Cases are created manually or loaded from a simulated file. It does not connect to production trading, settlement, matching, reference-data, identity, workbench, or email systems.

The proposed case record **requires a trade/reference ID, exception category, security identifier, counterparty, quantity, trade date, intended settlement date, current status, and detected/received timestamp**. Missing or conflicting information is surfaced for analyst review rather than silently inferred.

The workflow uses deterministic checks for eligibility, required fields, explicit field comparisons, and configured cutoff calculations. AI may summarize the visible evidence, suggest a supported cause and next step, and draft text. The displayed confidence value is a provisional rules-based evidence-quality score—not a model probability—and its equal-weight rubric and bands require validation.

### Human authority and hard controls

1. The analyst confirms or corrects the proposed classification, priority, and next step before normal case progression.
2. For every outbound message, the analyst selects the recipient and channel, reviews the draft, and explicitly approves it. The MVP does not send real messages.
3. The agent never changes trade records, settlement instructions, or funds. A message sent, recommendation made, or analyst note does not prove resolution; closure requires an authoritative operational status.
4. Every recommendation, supporting evidence reference, analyst decision, message revision and approval, escalation, and status change must be auditable. Control failures are hard guardrails, not trade-offs against speed or automation.

## Proposed agent workflow

1. **Ingest and link the exception** to the relevant trade and available operational records.
2. **Classify the break** as a settlement fail or confirmation mismatch, and identify missing or conflicting information.
3. **Prioritize the case** using time-to-settlement or proximity to a relevant cutoff as a leading signal, with financial exposure and client impact as possible additional factors.
4. **Gather evidence** from permitted sources and present the supporting records, discrepancies, and rationale to the analyst.
5. **Recommend a next step**—for example, request clarification, route to a responsible team, or escalate for urgent handling.
6. **Prepare or coordinate messaging** using relevant case facts and approved templates, while tracking replies and the case’s status.
7. **Verify closure** against an authoritative operational outcome rather than treating a sent message or an analyst’s note as proof of resolution.
8. **Escalate** unresolved, ambiguous, cutoff-critical, or otherwise policy-defined cases to the responsible human owner.

This describes a proposed workflow, not a final autonomy decision. The above section of Human authority lists the handoff between human and agent with the controls in place.

### Urgency, SLA, and notification policy

Cutoff proximity is the primary urgency signal. Validated exposure or client-impact signals may raise priority, but do not lower it. The PRD's P1–P4 thresholds and staffed-minute acknowledgement/review targets are **illustrative, configurable demo policy**; they are not validated bank, market, or settlement-utility SLAs. Priority can rise automatically under the configured rules; a downgrade requires analyst confirmation and a recorded reason.

The workbench is authoritative for notifications and explicit acknowledgement. Secure enterprise email is a secondary, minimal-metadata alert channel; half-time reminders are workbench-only. In the demonstrator, email is simulated. A delivery failure does not pause or reset SLA clocks and is not acknowledgement. Workbench unavailability invokes the existing offline contingency while email remains alert-only; exhaustion of both approved channels also invokes contingency. The Operations Duty Manager is the last automated escalation recipient.

## Candidate KPIs considered

| KPI | Proposed definition | Why it matters |
|---|---|---|
| **Median time to resolution** | Time from exception detection or intake to verified closure, reported separately for each break category | Measures whether the workflow shortens the operational resolution cycle |
| **Straight-through resolution rate** | Eligible breaks closed without analyst intervention ÷ all eligible breaks | Measures automation of resolution, not simply automation of messaging |
| **Average handling time** | Analyst active work time per break; distinguish active handling from elapsed time waiting for responses | Shows whether the product reduces manual effort without conflating it with external waiting |
| **First-contact resolution rate** | Breaks resolved after the first appropriate message exchange ÷ breaks for which messaging is appropriate | Tests whether evidence gathering and message preparation improve resolution effectiveness |
| **Cutoff / settlement outcome** | Share of in-scope cases resolved before the relevant cutoff; report settlement fails distinctly | Connects workflow performance to operational timing |
| **Triage quality** | Precision and recall for priority and routing against an operations-reviewed sample | Checks whether the agent is surfacing the right cases to the right owners |
| **Message quality** | Share of drafted messages approved without material edits, with incorrect, incomplete, and misrouted messages tracked separately | Tests the usefulness and reliability of agent-assisted communication |
| **Backlog and aged-break rate** | Open exceptions and cases past defined age thresholds, segmented by category and urgency | Indicates whether the workflow improves the queue overall |
| **Adoption and override rate** | Share of eligible cases handled through the workflow; analyst overrides and override reasons | Helps distinguish an ineffective product from a poor fit, missing context, or unsuitable policy |
| **Control guardrails** | Unauthorized actions, messages sent without required approval, incorrect operational changes, and audit-trail completeness | Ensures that efficiency is not achieved by weakening controls |

## How success is measured in this case study

The primary outcome is **medium time to verified resolution**, measured from detected/received time to authoritative closure and reported separately for settlement fails and confirmation mismatches. Supporting metrics are analyst active handling time and straight-through resolution (STP) rate. STP permits the required analyst triage confirmation and per-message approval; it excludes additional manual investigation or rework. The eligible-case denominator and manual-review exclusions must be reported explicitly.

Classification/routing quality, material message-edit rate, manual-review/override rate, backlog and aged-break rate, and cutoff/settlement outcomes diagnose whether improvements are real. Establish a comparable baseline before setting numerical targets. Unauthorized outbound messages, autonomous operational changes, and incomplete audit trails are hard guardrails.

## Artifacts

- [Full PRD](./PRD/PRD_%20Equities%20Post-Trade%20Exception%20Triage%20and%20Messaging%20Assistant.md) — users, intake and eligibility, triage, evidence-quality scoring, approval, metrics, urgency bands, missed-SLA escalation, notification templates, and dispatch-failure handling.
- [End-to-end agent architecture/workflow diagram](./PRD/post-trade-agent-architecture-workflow.png) ([editable Mermaid source](./PRD/post-trade-agent-architecture-workflow.mmd)) — the sequential triage path, two analyst checkpoints, independent SLA notifications, and future closure-source dependency.
- [SLA breach and escalation sequence diagram](./PRD/sla-breach-escalation-sequence.png) ([editable Mermaid source](./PRD/sla-breach-escalation-sequence.mmd)).
- [Durable notification outbox architecture](./PRD/Durable%20Notification%20Outbox%20%E2%80%94%20Technical%20Architecture.md) and [architecture diagram](./PRD/durable-outbox-architecture.png) ([editable Mermaid source](./PRD/durable-outbox-architecture.mmd)).
- [PostgreSQL reference schema](./PRD/durable-outbox-schema.sql).
- [Simulated Python outbox worker](./PRD/outbox_worker.py), [worker instructions](./PRD/Durable%20outbox%20worker%20%28simulated%20MVP%29.md), [dependencies](./PRD/requirements.txt), and [retry/idempotency tests](./PRD/test_retry_policy.py).

The worker and dispatch previews are simulated-only; the worker has no real workbench or email adapter. The reference outbox is notification infrastructure, not the end-to-end triage agent or an approval engine.

## What remains before a credible end-to-end demonstration or operational pilot - Shortcomings

The repository now documents product rules, an end-to-end architecture/workflow diagram, and a notification/outbox reference implementation. **It does not yet provide a runnable end-to-end case-triage prototype or a reviewed evaluation dataset and results. Those are the next demonstrator artifacts; they should use synthetic cases and make the approval checkpoints visible.**

Before any operational pilot, validate the evidence sources and freshness rules, authoritative closure source, cutoff calendar and staffed-operations calendar, exposure/client-impact thresholds, triage cause taxonomy and score bands, permitted next-step catalogue, escalation ownership by exception type, and baseline data. Production use would also require institution-approved integrations, security and records review, resilience testing, monitoring, and operational runbooks. No production integration or outcome claim is made here.

## Trade-off decisions

The product judgment is to automate evidence organization and coordination while keeping consequential decisions with accountable operations staff. The key trade-off is reducing repetitive investigation and communication effort without confusing model confidence with certainty, notification delivery with acknowledgement, or a message with verified settlement resolution. The case is successful only if a measured pilot improves resolution and handling outcomes while all control guardrails hold.
