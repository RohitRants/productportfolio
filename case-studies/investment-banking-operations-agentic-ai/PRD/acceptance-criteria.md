# Acceptance criteria: post-trade exception workflow

These criteria describe the synthetic demonstrator and the expected behavior of a future controlled pilot. They do not claim production integration or approved institutional policy.

## A. Case triage product

### AC-01 — Eligible case intake

**Given** a synthetic equity settlement fail or confirmation mismatch with all required fields  
**When** the case is submitted for triage  
**Then** the workflow displays the case category, source references, detected/received time, and fields used for comparison  
**And** eligibility and field comparisons are performed by deterministic rules  
**And** the case is not shown as resolved.

### AC-02 — Missing critical identifier

**Given** an otherwise complete in-scope case with a missing or invalid unique trade/reference ID  
**When** eligibility is evaluated  
**Then** the case is held for manual review with the missing identifier shown as the reason  
**And** no normal cause recommendation or external-message draft is available, regardless of score.

### AC-03 — Supported confirmation mismatch

**Given** two traceable confirmation records disagree on a supported field and the configured authoritative source for that field is known  
**When** the evidence is compared  
**Then** the UI displays both values, their source references, timestamps, and the field-level authority  
**And** the system may propose a mismatch classification for analyst review  
**And** no trade record is changed.

### AC-04 — Unresolved material source conflict

**Given** a material field discrepancy whose authoritative source is unknown, conflicting, or stale  
**When** the cause and evidence-quality score are calculated  
**Then** the case is held for manual review even if the aggregate score is High  
**And** no normal resolution recommendation or external-message draft is available  
**And** any cutoff-driven urgency is still shown and escalated independently.

### AC-05 — Stale source evidence

**Given** a decisive dynamic source outside the configured freshness window or a static source not effective for the trade date  
**When** triage is attempted  
**Then** the UI identifies the stale source and its timestamp  
**And** the case is held until a fresh authoritative source is available or an analyst records the approved manual disposition.

### AC-06 — Evidence-quality score

**Given** the same case fields, source references, timestamps, and configured rules  
**When** the score is calculated more than once  
**Then** each of the four components and the total are identical  
**And** each component displays its points and reason  
**And** the number is labeled “evidence quality,” never model confidence or probability  
**And** any hard-stop condition overrides the numeric band.

### AC-07 — Unknown cutoff

**Given** the cutoff timestamp or applicable calendar cannot be verified  
**When** the case is prioritized  
**Then** the queue shows “P2 — High (unverified)” as a temporary review default  
**And** the case remains in manual review  
**And** normal resolution recommendations and external drafts are blocked until analyst verification  
**And** the UI does not represent the temporary band as verified case risk.

### AC-08 — Priority increase during an active SLA

**Given** an acknowledgement or review SLA is already running  
**When** the case enters a more urgent priority band  
**Then** the existing clock is not restarted  
**And** the due time is the earlier of the existing due time and the recalculated due time from the original milestone start  
**And** an already-passed recalculated deadline is marked breached immediately  
**And** the cutoff clock remains continuous while internal SLAs count only configured staffed minutes.

### AC-09 — Analyst correction or hold

**Given** a proposed classification, priority, or next step  
**When** the analyst corrects it or selects manual review  
**Then** the original proposal, revised value, analyst identity, timestamp, and reason are recorded  
**And** the workflow does not silently overwrite the original recommendation.

### AC-10 — Recipient authorization

**Given** a message draft and a recipient selected by the analyst  
**When** the recipient is missing, unauthorized, or not eligible for that case/message type  
**Then** approval is blocked with a clear reason  
**And** no dispatch is attempted  
**And** the rejected selection is recorded in the audit history.

### AC-11 — Message approval is not sending

**Given** a valid draft and eligible recipient/channel  
**When** the analyst reviews and approves the draft in the demonstrator  
**Then** the exact approved text, recipient, channel, approver, and approval time are recorded as simulated  
**And** no real message is sent  
**And** any material edit requires a new approval.

### AC-12 — Deferred trade lifecycle cases

**Given** a possible duplicate, amendment, cancellation, partial settlement, holiday/calendar ambiguity, or a case of uncertain actionability after cutoff  
**When** the case is encountered  
**Then** it is flagged and routed to manual review  
**And** records are not automatically merged, overwritten, closed, or treated as fully settled  
**And** prior versions and audit events remain available.

### AC-13 — Verified closure

**Given** an open case with a recommendation, analyst note, approved draft, sent message, or delivery receipt  
**When** no authoritative operational closure event is present  
**Then** the case remains open  
**And** the UI explains that communication is not proof of resolution.

**Given** a case with an authoritative operational status event and source reference  
**When** the closure condition is met  
**Then** the case may be marked resolved  
**And** the status event, source, and timestamp are included in the audit trail.

## B. Notification outbox subsystem

### AC-14 — Duplicate logical notification event

**Given** the same business event is submitted more than once with the same stable business idempotency key  
**When** the outbox processes the request  
**Then** it reuses the existing logical event and does not create duplicate recipient/channel deliveries  
**And** a legitimate later escalation stage receives a distinct event key.

### AC-15 — Notification dispatch failure

**Given** a workbench or secure enterprise email dispatch attempt fails 
**When** the dispatcher records the failure  
**Then** the delivery state and attempt are auditable  
**And** retry/fallback follows the configured channel policy  
**And** delivery failure does not pause, reset, or satisfy an SLA clock  
**And** dispatch failure is visible to operations  
**And** the approved offline contingency is flagged when its trigger condition is met.

### AC-16 — Delivery is not acknowledgement

**Given** a notification is queued, accepted by a provider, or delivered  
**When** the assigned human has not explicitly acknowledged in the authoritative workbench  
**Then** the acknowledgement milestone remains incomplete  
**And** the applicable SLA clock and escalation continue.

### AC-17 — Outbox and triage are distinct

**Given** the notification outbox has successfully delivered an alert  
**When** an interviewer or user reviews the case  
**Then** the alert delivery is not represented as proof that triage, message approval, or case resolution succeeded.
