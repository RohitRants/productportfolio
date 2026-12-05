# Durable Notification Outbox — Technical Architecture

**Status:** Reference design for interview discussion  
**Scope:** Durable notification events and idempotent retries for SLA-breach/escalation alerts  
**Reference database:** PostgreSQL  
**MVP boundary:** Synthetic cases and simulated workbench/email dispatch only; no bank-system integration or real email sending.

## 1. Design goals and guarantees

- Persist every SLA/priority notification event reliably and atomically with the workflow-state transition that created it.
- Deliver to the approved channels: workbench and secure enterprise email.
- Support independent delivery attempts per recipient and channel, with immediate cross-channel fallback when a channel fails.
- Retry failures at **T+1, T+5, and T+15 minutes** after the initial attempt, then mark terminal delivery failure and invoke the defined offline contingency where required.
- Use stable event and delivery identifiers to suppress duplicate internal events and make retries idempotent.
- Provide **durable at-least-once dispatch**, not exactly-once email delivery. A provider can accept a message immediately before a worker crash, leaving the sender unable to know whether a retry will duplicate it.
- Keep notification payloads to minimal metadata and a secure case reference. Do not put security identifiers, counterparties, quantities, or full evidence in outbox payloads or email.
- Keep delivery state, recipient acknowledgement, and SLA completion as distinct concepts. Email is alert-only; acknowledgement is explicit acceptance in the workbench.

## 2. Component architecture

```mermaid
flowchart LR
    UI[Operations Workbench] --> WF[Case and SLA Workflow Service]
    TIMER[SLA Deadline Evaluator] --> WF
    WF -->|single PostgreSQL transaction| DB[(PostgreSQL workflow database)]
    DB --- STATE[Case/SLA state]
    DB --- EVENT[Notification event outbox]
    DB --- DELIVERY[Per-recipient/channel deliveries]
    DB --- ATTEMPT[Append-only attempt log]
    WORKER[Outbox Dispatcher Workers] -->|claim due rows with leases| DB
    WORKER --> ROUTER[Channel Router]
    ROUTER --> WBA[Workbench Notification Adapter]
    ROUTER --> EML[Secure Email Adapter]
    WBA --> WBN[Workbench Notification Store]
    EML --> ESP[Enterprise Email Provider]
    WBN --> OP[Authorized Operations Users]
    ESP --> OP
    WORKER --> OBS[Metrics, logs, alerts]
    HEALTH[Service health / offline-contingency runbook] -. workbench unavailable or all channels fail .-> DUTY[Operations Duty Manager / existing offline process]
    DB -. durable timestamps: timers continue across outages .-> TIMER
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| **Case and SLA Workflow Service** | Applies an analyst/lead acknowledgement, review milestone, priority change, breach, escalation, handoff, or cancellation. Owns the business state transition. |
| **SLA Deadline Evaluator** | Finds due acknowledgement/review milestones using persisted `due_at` timestamps and the configured staffed-operations calendar. It evaluates deadlines against wall-clock time; service downtime does not pause them. |
| **PostgreSQL workflow database** | Stores workflow state, immutable notification event records, per-recipient/channel delivery state, and append-only attempts. The event/outbox rows share the same transaction boundary as the originating SLA/priority transition. |
| **Outbox Dispatcher Workers** | Claim due deliveries with short leases, render an approved template from allowlisted metadata, call the channel adapter, and record each attempt/result. Multiple workers can operate concurrently. |
| **Channel adapters** | Implement workbench and enterprise-email delivery separately, with channel-specific status mapping, retryability, and provider correlation IDs. Email is a simulated adapter in the MVP. |
| **Monitoring and offline contingency** | Detect workbench unavailability, event-store/dispatch failure, exhausted retries, or both channels failing. It raises an operational failure condition and invokes the existing contingency; it does not invent an unapproved channel. |

## 3. Transaction and delivery flow

1. The workflow service starts a PostgreSQL transaction.
2. It locks/updates the relevant case and SLA milestone state—for example, `review_start` becomes breached or a team-lead acknowledgement escalates to the Operations Duty Manager.
3. In the **same transaction**, it inserts a `notification_event` using a stable `business_event_key` and inserts one `notification_delivery` row per recipient/channel. For a workbench alert, the email fallback delivery is created immediately where policy calls for it; it is not delayed until retries finish.
4. Unique constraints make duplicate event creation and recipient/channel fan-out safe. If the transaction fails, neither the state transition nor notification event is committed.
5. A dispatcher selects due delivery rows using `FOR UPDATE SKIP LOCKED`, sets a short lease, increments the attempt number, and commits the claim.
6. The worker writes an attempt-started record, calls the adapter outside the database transaction, then records the result. Never hold a database row lock while waiting for an email provider or workbench service.
7. On retryable failure, set `next_attempt_at` to the appropriate retry time. Retry the same `delivery_id` and idempotency key. Workbench adapters should use a unique notification key; use provider idempotency support for email where available.
8. If workbench dispatch fails, attempt secure-email fallback immediately. If the workbench itself is unavailable, email remains alert-only and the existing offline contingency is invoked until an acknowledgement can be recorded in the workbench.
9. If email dispatch fails while the workbench remains available, keep the workbench alert active and retry email. If both channels fail, keep SLA/escalation timers running, raise a delivery-failure condition, and invoke the existing offline contingency.
10. At T+1, T+5, and T+15 minutes after the initial failed attempt, retry the affected channel. After the T+15 attempt fails, stop automated retries for that delivery, mark terminal failure, and preserve the case’s escalation state.
11. If the milestone is acknowledged/completed before a scheduled retry, cancel only obsolete pending deliveries for that milestone. Preserve prior attempts and leave other active SLA milestones untouched.
12. On recovery, replay only still-actionable deliveries using their original IDs. Deduplication prevents repeated state transitions or duplicate workbench notifications.

## 4. Event and idempotency model

Use two identifiers:

- **`event_id`:** UUID for one immutable logical notification event, such as `analyst_review_sla_breached` or `team_lead_ack_sla_breached`.
- **`delivery_id`:** UUID for delivery of that event to one recipient over one channel.

The business idempotency key is generated at the workflow transition boundary from immutable identifiers, for example:

```text
{case_id}:{sla_milestone_id}:{event_type}:{escalation_stage}:{event_occurrence}
```

`event_occurrence` distinguishes a legitimate later event from a duplicate request for the same transition. It should be an immutable transition/event number, not a timestamp string. The delivery idempotency key is derived from:

```text
{event_id}:{recipient_subject_id}:{channel}
```

A repeated request with the same business key returns the already-created event. A retry updates the existing delivery row and adds an attempt record; it never creates a new logical event. A distinct escalation tier or later SLA cycle gets a distinct event key.

**Delivery guarantee:** The outbox guarantees that committed workflow transitions have durable notification intent. Delivery is at least once. The workbench adapter can suppress duplicates using `delivery_id`. Email providers may not offer a strict idempotency contract, so a duplicate email remains possible if provider acceptance succeeds but the worker crashes before persisting that success. Include a stable notification reference in the email for support/debugging, without adding sensitive trade data.

## 5. Data and security boundaries

- Store a `case_id`/secure case reference plus allowlisted alert metadata (event type, priority, milestone, due time, cutoff-status summary, template ID/version). Do not persist full case evidence or full rendered email body in the outbox.
- Store internal recipient subject IDs/role IDs, not plaintext email addresses. Resolve delivery addresses through an approved identity/notification directory at dispatch time.
- Render templates from validated allowlisted fields. Escape source-provided text; treat all case values as data, never template instructions.
- Use a service identity with least privilege: workflow service may insert events/deliveries; dispatcher may claim/update deliveries and append attempts; audit readers are read-only. Protect sensitive workflow tables according to the bank’s access and retention requirements.
- Use TLS in transit and platform-approved encryption at rest. Do not include tokens or email addresses in logs. Sanitize error details and provider responses before persistence.
- Make attempt history append-only to application roles. Corrections are additive events, not edits that erase a prior dispatch result.
- Define retention, archival, regional placement, backup/recovery, and legal hold with the institution’s records and data-governance owners before production.

## 6. Operational monitoring

Monitor at minimum:

- Age of oldest due outbox delivery and count of pending/leased/retry/terminal-failure rows.
- Dispatch success/failure and latency per channel, with provider acceptance distinguished from confirmed email delivery if supported.
- Retry count and terminal failures by event type, priority, and channel.
- Expired worker leases, duplicate-key conflicts, and database/outbox transaction failures.
- Cases with active SLA breaches but no successful workbench notification, email fallback failure, or offline-contingency flag.
- Time between SLA breach event and first successful channel dispatch.

Page/incident behavior for the notification infrastructure itself must use the organization’s approved service-incident/on-call mechanisms. The product must not assume that its own failing notification channel can reliably report its own outage.

## 7. MVP versus production

**Demonstrable MVP:** PostgreSQL may be represented by a local/demo database or mocked repository; deterministic seed cases drive event creation; a fake worker advances through retry states; workbench notifications and secure emails appear as previews; no real email or bank-system connections are made.

**Production-oriented target:** Bank-approved highly available PostgreSQL or equivalent managed relational service, transactional state/outbox writes, independent worker deployment, approved identity resolution, real workbench/email adapters, durable monitoring, backup/recovery, operational runbooks, security review, and tested recovery/replay. Selection of the deployment topology and any message broker is an architecture decision for the actual institution; a broker can distribute work but does not replace the database outbox or transaction boundary.

## 8. Reference schema

See [durable-outbox-schema.sql](./durable-outbox-schema.sql) for PostgreSQL DDL covering SLA milestones, notification events, per-recipient/channel deliveries, attempt history, constraints, and worker indexes.

The schema is illustrative and should be reconciled with the bank’s canonical case/identity models, records-retention policy, and existing workflow database before implementation.
