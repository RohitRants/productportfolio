# PRD: Equities Post-Trade Exception Triage and Messaging Assistant

**Status:** Demonstrable-MVP decisions confirmed; production validation pending
**Product type:** Demonstrable MVP / interview case study  
**Initial scope:** Equities settlement fails and trade-confirmation mismatches

> This PRD distinguishes confirmed MVP decisions, illustrative demo policy, and items requiring validation before an operational pilot. It does not imply integration with live bank systems or autonomous operational execution.

## 1. Target users

### Primary user: Equity Post-Trade Operations Analyst

The analyst uses the workbench to review eligible settlement fails and trade-confirmation mismatches, inspect the evidence assembled for each case, assess the agent’s classification and priority, choose a recommended next step, and review or edit a proposed resolution-message draft.

The analyst remains accountable for selecting the recipient and communication channel and approving every outbound message. The analyst also determines whether the evidence is sufficient to proceed, requires correction, or should be escalated.

### Secondary user: Operations Team Lead

The team lead oversees the queue, reviews urgent or escalated cases, and supports consistent handling across analysts. Queue and dashboard details remain to be designed; the missed-SLA escalation authority is specified below.

The missed-acknowledgement escalation path is defined in Sections 8–9: analyst SLA breaches escalate to the team lead, a missed team-lead acknowledgement escalates to the Operations Duty Manager, and a missed Duty Manager target invokes the existing offline contingency. Exception-type-specific escalation triggers beyond this SLA policy remain to be designed.

## 2. Entry points

### MVP entry: simulated import or manual case creation

For the demonstrable MVP, cases enter through a simulated exception-file import or manual case creation. The MVP does not connect to production trade, settlement, matching, messaging, or reference-data systems.

The entry experience should make the source and simulated nature of the case clear. An imported or manually created case should be available for eligibility checks before it is presented as ready for agent-assisted triage.

### Later-state integrations (not MVP commitments)

Potential future entry points may include exception feeds from trade/settlement platforms or matching utilities. The systems, integration method, permissions, and operational data contracts have not yet been selected and must not be assumed in the MVP.

## 3. Eligible case criteria

A case is eligible for agent-assisted triage when all of the following are true:

1. It is an **equity settlement fail** or **equity trade-confirmation mismatch** within the agreed MVP taxonomy.
2. It has a usable trade/reference ID
3. It contains enough information to assess urgency and, where relevant, compare records.
4. It includes the minimum case fields below, or any missing category-specific information is explicitly identified and the case is held for manual review rather than treated as fully triageable.

### Minimum case fields

- Trade/reference ID (source business identifier)
- Exception category
- Security identifier
- Counterparty
- Quantity
- Trade date
- Intended settlement date
- Current status
- Detected or received timestamp

The trade/reference ID identifies the source business record; the case ID identifies the internal workflow record. They are distinct identifiers and must not be used interchangeably.

The MVP should show missing or invalid required information to the analyst and explain why the case cannot proceed through normal agent-assisted triage. The agent must not silently infer missing facts.

### In-scope exception taxonomy

**Settlement fails:** the starter cause taxonomy includes late or missing instruction, SSI mismatch, insufficient securities or cash, and counterparty or venue issue.

**Trade-confirmation mismatches:** the starter comparison fields include quantity, price, trade date, settlement date, counterparty, and security identifier.

The taxonomy is intentionally limited for the MVP. Cases with an unsupported or unclear exception type should be marked out of scope or routed for manual review; the agent should not force-fit them into a supported category.

### Ineligible or deferred cases

A case should not enter normal agent-assisted triage when it is outside the two MVP categories, is not an equity case, lacks a usable trade/reference ID, or lacks required information needed to assess the case safely. Such cases should be visibly held for manual review, with the reason recorded. The exact handling of duplicates, amended trades, cancellations, partial settlements, market holidays, and cutoff exceptions remains open for later validation.

## 4. AI triage logic

### Purpose and decision boundary

The agent assists with investigation and prioritization of eligible equity settlement fails and trade-confirmation mismatches. It assembles available evidence, proposes a supported exception classification, ranks urgency, explains the rationale, and recommends a next step. It does not make an unreviewable final operational decision.

The system must distinguish **deterministic policy checks** from **AI-generated interpretation**:

- Eligibility, required-field validation, supported-category checks, cutoff-time calculations (once configured), and comparison of explicit trade fields should use transparent, testable rules wherever possible.
- AI may summarize evidence, propose a likely cause from the approved taxonomy, explain discrepancies, and draft a recommended next step and internal message.
- The agent must ground every case-specific claim in visible source records or case fields. It must identify missing, stale, conflicting, or unsupported evidence rather than inventing facts.
- The agent must not treat its language-model confidence statement as a calibrated probability or as an authorization to proceed.

### Triage sequence

1. **Validate eligibility and required fields.** Confirm the case is an in-scope equity exception with a usable reference ID and required data. Missing or invalid data is surfaced; the system does not silently infer it.
2. **Compare evidence.** For a confirmation mismatch, compare the supported fields (quantity, price, trade date, settlement date, counterparty, and security identifier). For a settlement fail, assess the available evidence against the starter cause taxonomy (late/missing instruction, SSI mismatch, insufficient securities/cash, or counterparty/venue issue).
3. **Propose a classification and cause.** Show the proposed category/cause with the evidence supporting it. If the cause is unsupported, evidence conflicts, or confidence is Low, withhold the normal resolution recommendation and route for manual review.
4. **Prioritize.** Rank cases primarily by time remaining to the relevant settlement cutoff or risk of missing it. Financial exposure and client impact are secondary factors. Exact cutoffs, thresholds, treatment of missing cutoff data, and tie-breaking rules remain to be validated and specified before an operational pilot.
5. **Recommend a next step.** Suggest an action consistent with the evidence and permitted workflow (for example, investigate a mismatch, request clarification, route internally, or escalate). The analyst reviews and confirms or corrects the proposed classification, priority, and next step.
6. **Prepare a message draft when appropriate.** The draft uses verified case facts and approved content patterns. It remains internal until the analyst selects recipient and channel and approves the message.
7. **Track the case and verify resolution.** A message or recommendation alone does not close a case. Closure requires an authoritative outcome/status; the source and exact closure criteria remain to be confirmed.

### Required explanation in the triage view

For each case, present the proposed exception type and cause, urgency rationale, relevant cutoff/time information when available, financial exposure/client-impact signals when available, supporting records/fields, missing or conflicting evidence, confidence score and band, recommended next step, and any escalation reason. The analyst should be able to inspect source evidence behind each material assertion.

## 5. Confidence scoring

### Definition

The displayed score is a **provisional evidence-quality heuristic**, not a calibrated probability that the AI is correct. It must be labeled accordingly in the UI and documentation. The language model must not generate or modify the numeric score.

### Demonstration scoring rubric

For the demonstrable MVP, calculate a 0–100 score from four equally weighted checks. Each check contributes 25 points when fully satisfied, a documented partial value when partially satisfied, and 0 when not satisfied:

| Evidence-quality check | What it evaluates |
|---|---|
| **Required-field completeness** | Whether the required case fields and category-relevant fields are present and valid |
| **Source reliability** | Whether the evidence comes from the designated/available source for that field and has usable provenance |
| **Cross-record agreement** | Whether relevant records agree, or whether discrepancies are explicitly identified and bounded |
| **Freshness** | Whether the relevant records are recent enough for the case and its cutoff context |

The case view must show each component and its reason, not just the total. Partial-credit rules must be documented in the prototype’s scoring rubric so the same inputs produce the same score. This equal weighting and any partial-credit assignments are illustrative demo assumptions, not production policy.

### Provisional bands and behavior

| Score | Band | MVP behavior |
|---:|---|---|
| 80–100 | High | Present the proposed triage for analyst review; this is not an approval to act |
| 60–79 | Medium | Present with an explicit caution and evidence gaps for analyst review; no automatic action |
| 0–59 | Low | Withhold the normal resolution recommendation and route to manual review |

The bands are provisional and must be validated against operations-reviewed cases before any production use. Any unsupported cause, material conflict in evidence, or invalid required identifier triggers manual review regardless of the total score. A high score does not remove either human approval checkpoint.

## 6. Human approval workflow

### Checkpoint 1: Analyst confirms triage

The agent displays its proposed classification, priority, evidence-quality score, rationale, and next step. The assigned analyst must explicitly confirm or correct the classification, priority, and next step before the case proceeds to message drafting or another workflow step. The analyst’s decision and any correction/reason are recorded. Low-confidence, conflicting-evidence, and unsupported-cause cases are held for manual review rather than receiving a forced recommendation.

### Checkpoint 2: Analyst approves each outbound message

If communication is appropriate, the agent creates an internal draft. The analyst selects the intended recipient and channel, reviews and edits the draft as needed, and explicitly approves each outbound message. The MVP does not send messages directly to counterparties or clients, choose the recipient/channel autonomously, or bypass per-message approval. A message approval is separate from triage confirmation.

### Team-lead escalation

The operations team lead handles missed analyst acknowledgement/review SLAs; the Operations Duty Manager is the final automated recipient when the team lead misses the same-tier acknowledgement target. The offline contingency follows if the Duty Manager target expires. These SLA escalation steps are specified in Sections 8–9. Exception-type-specific routing triggers beyond this SLA policy remain to be defined. The analyst remains responsible for selecting the recipient and channel and approving every outbound message; the MVP does not add a second message-approval checkpoint.

### Audit and accountability requirements

Record the evidence and source references shown to the analyst, the agent’s proposed classification/priority/score/next step, the analyst’s confirm/correct decision and reason, the original and edited message drafts, recipient/channel selected by the analyst, approval identity and timestamp, escalation events, and verified case-status changes. The agent must not change trade records, settlement instructions, or funds.

## 7. Success metrics and guardrails

### Outcome metric — primary

**Time to verified resolution** is the primary outcome metric.

- **Definition:** Elapsed time from the case’s detected/received timestamp to the timestamp when an authoritative operational status confirms closure.
- **Reporting:** Report median and distribution by exception category (settlement fail vs. confirmation mismatch), with appropriate cuts by urgency where the data supports it.
- **Measurement condition:** A sent message, agent recommendation, or analyst note alone does not count as resolution. The closure event must be supported by an authoritative operational status.

### Supporting metrics

| Metric | Definition | Interpretation |
|---|---|---|
| **Straight-through processing (STP) rate** | Eligible cases resolved without additional manual investigation or rework beyond required analyst triage confirmation and per-message approval, divided by all eligible cases | Measures workflow automation while acknowledging mandatory control checkpoints; it does not mean “no human touch” |
| **Analyst handling time** | Active analyst touch time per case, excluding time waiting for counterparties, other teams, or settlement events | Measures reduction in manual effort; should not be confused with elapsed time to resolution |

The eligible-case denominator and any exclusions must be explicit and consistently applied. Report the number and reasons for cases held for manual review so that STP cannot appear to improve simply because difficult cases were excluded without visibility.

### Diagnostic quality measures

These measures help determine whether speed and STP improvements are being achieved without degrading the work product. Report them separately by exception category where feasible.

- **Classification and routing quality:** Operations-reviewed accuracy of the proposed exception classification and destination/owner. Use a reviewed sample with documented ground truth; define precision/recall or an equivalent scoring method before evaluation.
- **Message-draft material-edit rate:** Share of reviewed drafts requiring a material factual or operational edit before approval. Track edit reasons, including incorrect facts, missing context, wrong recipient/channel details, and unsuitable wording. A high approval-without-material-edit rate is desirable only if safety and completeness remain acceptable.
- **Manual-review/override rate:** Share of cases held, corrected, or overridden by analysts, with reasons such as low confidence, unsupported cause, conflicting evidence, missing data, or incorrect priority. This is a diagnostic signal, not automatically a failure; some escalations are intended controls.

### Hard control guardrails

The following are non-negotiable guardrails for the MVP and must not be traded off against faster resolution or higher STP:

1. **Outbound message approval:** 100% of outbound messages must have a recorded human approval before sending.
2. **No autonomous operational changes:** Zero agent-initiated changes to trade records, settlement instructions, or funds.
3. **Audit completeness:** Complete audit records for all agent recommendations and human decisions, including the evidence shown, score/rationale, analyst confirmation or correction, message draft and edits, approval identity/time, escalation, and status changes.

Any breach is treated as a control incident requiring investigation; it is not averaged into an efficiency metric.

### Baseline and target setting

Before a pilot, establish a baseline for each break category using a comparable population and consistent eligibility rules. Validate the availability and reliability of detected/received timestamps, authoritative closure timestamps, active handling-time data, case eligibility, review labels, and message-approval/audit events.

Set numerical improvement targets only after the baseline and denominators are validated with operations stakeholders. The PRD intentionally does not invent target percentages at this stage. Compare pilot outcomes against the baseline and review both the primary outcome and guardrails; do not declare success from faster resolution alone if quality or control measures deteriorate.

### Evaluation segmentation

At minimum, report results separately for:

- Settlement fails versus trade-confirmation mismatches.
- The illustrative P1–P4 demo urgency bands; production thresholds must be validated before an operational pilot.
- Cases completed through normal agent-assisted flow versus cases held for manual review.

Where the sample size permits, additional analysis may segment by cause, exposure, or client impact, subject to appropriate access and data controls.

## 8. Priority bands and escalation SLAs

### Policy status and clock conventions

The thresholds below are **illustrative, configurable demo policy**, not a claim about any specific bank, market, or settlement utility SLA. Validate them against applicable market calendars, settlement cycles, desk procedures, staffing model, and escalation policy before operational use.

- The **time-to-cutoff clock is continuous** and determines the cutoff-proximity band.
- Internal acknowledge/review SLAs use **staffed operations minutes** within the configured support window.
- These SLAs govern internal response and escalation milestones, not final resolution. End-to-end time to verified resolution remains a separate KPI because counterparties, settlement events, and other dependencies may be outside the team’s control.
- Recalculate priority when case status, cutoff data, exposure/client-impact data, or other relevant evidence changes, and as time passes toward cutoff.

### Cutoff-based urgency bands

| Priority | Cutoff-based entry rule | Analyst acknowledgement | Start analyst review | Escalation and update behavior |
|---|---|---:|---:|---|
| **P1 — Critical** | 1 hour or less to the relevant settlement cutoff, or the cutoff has passed but the case is still actionable | Within 10 staffed minutes | Within 15 staffed minutes | Notify/escalate to the team lead if no analyst is assigned at 10 staffed minutes. Provide a case update at least every 15 staffed minutes while active. |
| **P2 — High** | More than 1 hour and up to 4 hours to cutoff | Within 30 staffed minutes | Within 60 staffed minutes | Notify/escalate to the team lead if no analyst is assigned at 30 staffed minutes; escalate immediately if the case enters P1. |
| **P3 — Elevated** | More than 4 hours to cutoff, with the cutoff due within 1 business day | Within 2 staffed hours | Within 4 staffed hours or before cutoff, whichever comes first | Notify the team lead if an acknowledgement or review SLA is missed; raise priority if the cutoff clock enters a higher band. |
| **P4 — Routine** | More than 1 business day to cutoff | Within 1 staffed day | Within 2 staffed days | Notify the team lead if an acknowledgement or review SLA is missed; raise priority if the cutoff clock enters a higher band. |

“Acknowledge” means an assigned analyst has explicitly accepted ownership in the workbench. “Start review” means the analyst has opened the evidence and begun substantive case review; automated ingestion or AI triage alone does not satisfy this human-response milestone.

### Overrides, unknown cutoffs, and priority changes

- **Exposure and client impact:** A validated high-exposure or material-client-impact signal may raise a case by one priority tier. These secondary signals may raise priority but may not lower the cutoff-based priority. The criteria for “high” exposure or “material” client impact must be configured and validated with operations; the MVP must display the signal and its source.
- **Missing or unverifiable cutoff:** Mark the case **“Priority unverified — cutoff missing/uncertain,”** temporarily assign **P2 — High**, and require analyst verification of the cutoff before the normal triage can proceed. Recalculate the cutoff-based band once verified. If available evidence indicates an already missed but still actionable cutoff, use P1 pending review.
- **Automatic escalation only:** The system may raise priority automatically when the continuous cutoff clock enters a more urgent band or a configured secondary risk override applies. It must not automatically lower priority. A downgrade requires analyst confirmation and a recorded reason.
- **Missed SLAs:** A missed acknowledgement or review SLA generates a team-lead notification/escalation. If urgency worsens before that timer expires, the case is immediately raised to the more urgent band and the corresponding response expectations apply; escalation must not wait for the old-band timer.
- **No autonomous operational action:** A priority change or escalation changes queue visibility/notification only; it does not authorize sending a message, changing trade or settlement data, or taking another external action.

### MVP display and audit requirements

For every case, display the current priority, the cutoff timestamp and time remaining when verified, the signal(s) that set or raised priority, the active acknowledgement/review SLA clocks, and any missed-SLA or escalation status. Record priority changes, source evidence, recalculations, analyst-confirmed downgrades and reasons, SLA events, notifications, and team-lead acknowledgements in the audit trail.

## 9. Missed-SLA workflow and notification matrix

### Workflow

1. **Start the applicable SLA clock.** When a case is assigned, start its acknowledgement clock. Once the analyst acknowledges ownership, start the review clock. Use the clock for the current priority band and the configured staffed-operations calendar; retain the continuous settlement-cutoff clock separately.
2. **Send the initial analyst alert.** Notify the assigned analyst in the workbench when a case is assigned or its priority changes. Show the case, current tier, required milestone, deadline, cutoff context, and direct link to review evidence.
3. **Send the half-time reminder.** If the acknowledgement or review milestone remains incomplete at 50% of its applicable SLA window, send one reminder to the assigned analyst. A reminder does not reset or extend the SLA.
4. **Detect breach.** If the milestone is incomplete at the deadline, mark the relevant SLA as breached and notify the analyst and operations team lead. Raise the case’s visibility in the workbench and record the breach. Do not change the cutoff/exposure-based priority solely because an internal SLA was missed.
5. **Team-lead acknowledgement.** Start a team-lead acknowledgement clock using the same tier-based acknowledge target: P1 10 staffed minutes, P2 30 staffed minutes, P3 2 staffed hours, and P4 1 staffed day. Send one reminder halfway through that interval if the lead has not acknowledged. If the target expires, immediately escalate to the Operations Duty Manager.
6. **Recompute urgency independently.** If the continuous cutoff clock enters a higher urgency band, raise the priority immediately and apply the new band’s response expectations. Exposure/client-impact overrides may also raise priority under Section 8. SLA-breach status remains a distinct flag. Priority downgrades require analyst confirmation and a recorded reason.
7. **Resolve or hand off.** The assigned analyst or team lead records the next handling owner/action. Clear the SLA-breach flag only when the breached milestone is completed or the case is explicitly handed off with a recorded reason; preserve the breach and notification history in the audit log. Case resolution remains governed by verified operational closure, not by acknowledgement or escalation.

### Auto-escalation notification matrix

| Event | Assigned analyst | Operations team lead | Operations Duty Manager | Workbench behavior / audit |
|---|---|---|---|---|
| Case assigned or newly raised to a higher priority | Immediate in-workbench notification | No routine notification unless the case enters P1 under the Section 8 rule or an SLA is breached | None | Show current tier, relevant SLA deadlines, cutoff information, and action required; log assignment/priority event |
| 50% of acknowledgement SLA elapsed; not acknowledged | One reminder | None | None | Mark “acknowledgement due soon”; do not reset clock |
| 50% of review SLA elapsed; review not started | One reminder | None | None | Mark “review due soon”; do not reset clock |
| Analyst acknowledgement SLA missed | Breach notification | Immediate escalation notification | None | Mark acknowledgement SLA breached; elevate queue visibility; record deadline, recipients, and timestamps |
| Analyst review-start SLA missed | Breach notification | Immediate escalation notification | None | Mark review SLA breached; elevate queue visibility; record deadline, recipients, and timestamps |
| Team lead has not acknowledged at half of the tier target | No additional alert unless case status changes | One reminder | None | Keep “team-lead acknowledgement due soon” visible; do not reset clock |
| Team-lead acknowledgement target missed | Notify of continued escalation | Breach/repeat notification | Immediate next-level escalation notification | Keep case in escalated queue; start duty-manager acknowledgement SLA at current priority; log recipients and timestamps |
| Duty manager has not acknowledged at half of the tier target | No additional alert unless case status changes | Keep escalation visible | One reminder | Keep “duty-manager acknowledgement due soon” visible; do not reset clock |
| Duty-manager acknowledgement target missed | Keep case visibly escalated | Keep escalation visible; no new recipient | Repeat notification to duty manager | Duty manager is final automated recipient; retain persistent breach state and flag offline contingency; log repeated alert |
| Cutoff clock crosses into a more urgent band | Immediate priority-change alert | Notify according to Section 8 escalation rule and any active breach | Notify if already the active escalation tier or the case is routed there | Automatically raise priority; recalculate applicable response deadlines; never auto-downgrade |
| Analyst confirms priority downgrade | Notify analyst of saved decision | No routine notification | No routine notification | Require recorded reason; preserve old/new tier and evidence in audit history |

### Notification content and delivery constraints

Each alert should include a case identifier, exception category, current priority, missed or upcoming milestone, due time in the configured operations timezone, cutoff status/time remaining when known, current owner, and a link to the evidence/review view. Do not include unnecessary sensitive trade details in notification previews; detailed data remains inside the authorized workbench.

### Exception workflow: team lead fails to acknowledge

1. When the team-lead acknowledgement target expires, mark **“Team-lead acknowledgement SLA breached”** and notify the assigned analyst that the escalation has advanced.
2. Immediately notify the **Operations Duty Manager** with the case ID, category, current priority, cutoff context, original SLA breach, elapsed time, current owner, prior notifications, and a secure workbench link. Do not include unnecessary sensitive trade details in the notification preview.
3. Start a separate duty-manager acknowledgement timer using the current priority’s acknowledge target: P1 10 staffed minutes, P2 30 staffed minutes, P3 2 staffed hours, or P4 1 staffed day. The timer starts when the duty-manager alert is issued. A priority increase may shorten the applicable target; it must not extend an already-running deadline.
4. Send one reminder to the duty manager at 50% of that target. If the target expires without acknowledgement, repeat the notification, retain the case in the escalated queue, and mark **“Duty-manager acknowledgement SLA breached.”**
5. The Operations Duty Manager is the final automated recipient in the MVP. If that target also expires, keep the case visibly escalated and direct the workflow to the bank’s existing offline contingency process; do not invent or notify another role automatically.
6. Acknowledgement means the recipient explicitly accepts the escalation in the workbench. Opening a notification is not acknowledgement. Acknowledgement stops that recipient’s acknowledgement timer but does not resolve the case, erase earlier SLA breaches, authorize an outbound message, or change the underlying priority.
7. Keep SLA escalation status separate from cutoff/exposure-based priority. A missed acknowledgement adds an escalation flag and notification; priority changes only under Section 8 rules. Preserve all alerts, acknowledgements, handoffs, timers, and SLA breaches in the audit trail.

Auto-escalation is limited to **internal notifications, queue visibility, and escalation logging**. It must not send external messages, alter trade or settlement records, change funds, or otherwise execute an operational resolution. External messaging remains subject to the separate per-message human approval workflow.

## 10. Notification channels and templates

### Channel policy

- **Workbench:** Authoritative channel and system of record for all assignments, reminders, priority changes, SLA breaches, escalations, acknowledgements, and notification history. It displays the full case details only to authorized users, along with the action required and a secure case link.
- **Secure enterprise email:** Secondary alert channel for key events only: case assignment, priority increase, analyst acknowledgement/review SLA breach, team-lead acknowledgement breach with escalation to the Operations Duty Manager, and duty-manager acknowledgement breach. Send to the role(s) shown in the matrix below.
- **Half-time reminders:** Workbench only; do not send email reminders at the 50% point.
- **MVP behavior:** Email is represented by a simulated preview in the demonstrator. No real email integration or message delivery is included.
- **Email data minimization:** Email may contain only case ID, exception category, current priority, the relevant SLA event/deadline, cutoff context when needed, and a secure workbench link. Do not include security identifier, counterparty, quantity, account details, full trade content, or full evidence in email. Detailed information stays in the authorized workbench.
- These are internal workflow notifications, not resolution messages to counterparties. Any outbound counterparty/client message remains a separate analyst-reviewed and approved communication.

### Event-to-channel matrix

| Lifecycle event | Workbench | Secure enterprise email (simulated in MVP) | Recipient(s) |
|---|---|---|---|
| Case assigned | Persistent case alert with acknowledgement deadline and case link | Send assignment alert | Assigned analyst |
| Priority raised by cutoff or validated exposure/client-impact signal | Update priority, reason, active timers, and audit trail | Send priority-change alert | Assigned analyst; team lead when the case enters P1 or when Section 8 requires lead notification; Operations Duty Manager if already the active escalation tier |
| 50% of analyst acknowledgement or review SLA elapsed | One in-workbench reminder | None | Assigned analyst |
| Analyst acknowledgement or review-start SLA missed | Mark breached, raise queue visibility, show next action | Send breach/escalation alert | Assigned analyst and operations team lead |
| 50% of team-lead acknowledgement target elapsed | One in-workbench reminder | None | Operations team lead |
| Team-lead acknowledgement target missed | Mark lead SLA breached and show escalation advanced | Send next-level escalation | Assigned analyst, operations team lead, Operations Duty Manager |
| 50% of duty-manager acknowledgement target elapsed | One in-workbench reminder | None | Operations Duty Manager |
| Duty-manager acknowledgement target missed | Keep case visibly escalated; mark final automated tier breached and offline contingency required | Send final-tier breach/repeat alert | Operations Duty Manager; assigned analyst and team lead retain visible case status in the workbench |
| Recipient acknowledges or case is handed off | Update owner/status and audit trail | No routine email | Current recipient and relevant case participants through the workbench |

Email delivery or preview failure must not suppress the workbench alert, reset an SLA clock, or count as recipient acknowledgement. The failed delivery is logged and shown to the workbench user; no unapproved alternate channel is attempted by the MVP.

### Reusable notification templates

Template variables in braces are populated from case/workflow state. Email subject and body contain only minimal metadata; the workbench notification may include the richer authorized context.

#### 1. Case assignment — analyst

**Channel:** Workbench + simulated secure email  
**Subject:** `[Action required] {Priority} {CaseID} assigned — {ExceptionCategory}`

**Email body:**

> Case {CaseID} ({ExceptionCategory}) has been assigned to you at {Priority}. Please acknowledge ownership by {AcknowledgeDeadline} ({OperationsTimezone}). Cutoff status: {CutoffStatus}. Review the case securely: {WorkbenchLink}. This notification contains no trade-level details.

**Workbench CTA:** `Acknowledge case`  
The acknowledgement timer stops only after the analyst explicitly accepts ownership in the workbench.

#### 2. Half-time reminder — analyst

**Channel:** Workbench only  
**Title:** `Acknowledgement due soon — {CaseID}` or `Review due soon — {CaseID}`

**Message:** `The {Milestone} SLA for {CaseID} ({Priority}) is halfway elapsed. Complete {RequiredAction} by {Deadline}. The timer has not been reset. Open case: {WorkbenchLink}.`

**Workbench CTA:** `Open case`  
No email is sent at this reminder stage.

#### 3. Priority increase — analyst and applicable escalation recipient

**Channel:** Workbench + simulated secure email  
**Subject:** `[Priority raised] {OldPriority} → {NewPriority} — {CaseID}`

**Email body:**

> {CaseID} ({ExceptionCategory}) has been raised to {NewPriority} because {PriorityTriggerSummary}. Current cutoff context: {CutoffStatus}. Please review the updated response deadline in the secure workbench: {WorkbenchLink}. No operational action has been taken.

**Workbench CTA:** `Review updated priority`  
The email trigger/recipient follows Section 8 and the event matrix. A priority increase does not authorize a message to an external party.

#### 4. Analyst acknowledgement/review SLA breach — analyst and team lead

**Channel:** Workbench + simulated secure email  
**Subject:** `[SLA breached] {Milestone} — {Priority} {CaseID}`

**Email body:**

> The {Milestone} SLA for {CaseID} ({ExceptionCategory}, {Priority}) was missed at {BreachTime} ({OperationsTimezone}). Current cutoff context: {CutoffStatus}. Team-lead escalation is active. Review and record ownership in the secure workbench: {WorkbenchLink}.

**Workbench CTA:** Analyst: `Open case`; team lead: `Acknowledge escalation`.

#### 5. Team-lead half-time reminder

**Channel:** Workbench only  
**Title:** `Escalation acknowledgement due soon — {CaseID}`

**Message:** `The team-lead acknowledgement target for {CaseID} ({Priority}) is halfway elapsed. Acknowledge or record a handoff by {Deadline}. The SLA clock has not been reset. Open case: {WorkbenchLink}.`

**Workbench CTA:** `Acknowledge escalation`  
No email is sent at this reminder stage.

#### 6. Team-lead acknowledgement SLA missed — Duty Manager escalation

**Channel:** Workbench + simulated secure email  
**Subject:** `[Escalation advanced] Team-lead SLA missed — {Priority} {CaseID}`

**Email body to Operations Duty Manager:**

> The team-lead acknowledgement target for {CaseID} ({ExceptionCategory}, {Priority}) expired at {BreachTime} ({OperationsTimezone}). Prior SLA event: {OriginalBreachMilestone}. Current cutoff context: {CutoffStatus}. Please acknowledge the escalation by {DutyManagerDeadline} and record an owner/action in the secure workbench: {WorkbenchLink}.

**Email body to analyst/team lead:**

> The team-lead acknowledgement SLA for {CaseID} has expired and the case has advanced to the Operations Duty Manager. The case remains open and escalated. View status: {WorkbenchLink}.

**Workbench CTA:** Duty Manager: `Acknowledge escalation`; analyst/team lead: `View escalation status`.

#### 7. Duty Manager half-time reminder

**Channel:** Workbench only  
**Title:** `Final-tier acknowledgement due soon — {CaseID}`

**Message:** `The Operations Duty Manager acknowledgement target for {CaseID} ({Priority}) is halfway elapsed. Acknowledge or record a handoff by {Deadline}. The escalation remains active. Open case: {WorkbenchLink}.`

**Workbench CTA:** `Acknowledge escalation`  
No email is sent at this reminder stage.

#### 8. Duty Manager acknowledgement SLA missed — final automated tier

**Channel:** Workbench + simulated secure email  
**Subject:** `[Final-tier SLA breached] Offline contingency required — {Priority} {CaseID}`

**Email body to Operations Duty Manager:**

> The Operations Duty Manager acknowledgement target for {CaseID} ({ExceptionCategory}, {Priority}) expired at {BreachTime} ({OperationsTimezone}). The case remains open and visibly escalated. Follow the existing offline contingency process; the MVP will not notify another role automatically. Case status: {WorkbenchLink}.

**Workbench status:** `Duty Manager acknowledgement SLA breached — offline contingency required`  
**CTA:** `Open case and record action`  
This alert does not constitute case resolution or an external communication.

### Template and delivery controls

- Populate deadlines using the configured operations timezone and label the timezone explicitly.
- Do not include raw model reasoning or unverified cause assertions in notification previews. Show a neutral event description and link to evidence in the workbench.
- Escape or safely render user-/source-provided text; never treat case data as template instructions.
- Log template ID/version, recipient role, simulated/actual delivery status, timestamp, and related case/SLA event.
- If actual secure-email delivery is introduced later, it requires approved enterprise delivery configuration, access controls, retention rules, and delivery-failure handling review. The MVP only previews the message.

## 11. Notification dispatch errors and fallback protocols

### Operating principles

- A notification-delivery failure is **not** an acknowledgement, does not stop the SLA clock, and does not reset or extend any deadline.
- The workbench remains the authoritative place to accept ownership, acknowledge an escalation, and record decisions. Email is an alert-only fallback; email delivery, opening, or reply does not satisfy an acknowledgement milestone.
- A notification failure must not block the underlying escalation timer or advancement to the next recipient tier. Delivery retries and SLA/escalation timers run independently.
- Persist each notification event and its state to a durable event/outbox log before attempting delivery. Use the same event ID/idempotency key for retries so a retry or recovery does not create duplicate case events or advance escalation more than once.

### Dispatch/retry policy

For each notification event, record its event ID, case ID, SLA milestone, intended recipients, priority at creation, channel, template/version, attempt count, timestamps, delivery result, and next retry time.

| Situation | Immediate behavior | Retry/fallback | SLA and workflow behavior |
|---|---|---|---|
| Workbench alert dispatch fails but the workbench remains accessible | Mark the workbench notification failed and show the delivery error in the case/notification center | Attempt secure enterprise email fallback immediately; retry the failed workbench dispatch at T+1, T+5, and T+15 minutes | Keep the breach/priority state visible through any functioning workbench view; do not pause or reset SLA timers |
| Workbench is unavailable | Mark the workbench channel unavailable; attempt secure enterprise email fallback immediately | Retry the workbench alert at T+1, T+5, and T+15 minutes; retry email if its dispatch also fails | Because email cannot record acknowledgement, invoke the existing offline contingency immediately until the workbench can accept an acknowledgement. Continue SLA/escalation timers independently. |
| Secure email dispatch fails while the workbench alert succeeds | Keep the workbench alert active and show email delivery as failed | Retry email at T+1, T+5, and T+15 minutes | The recipient can acknowledge in the workbench. Email failure alone does not trigger offline contingency or pause the SLA. |
| Both workbench and secure email dispatch fail | Mark both channel states failed and raise a persistent delivery-failure condition | Continue the bounded retries on each channel at T+1, T+5, and T+15 minutes | Invoke the existing offline contingency immediately; keep SLA/escalation timers running and continue recipient-tier escalation on schedule. |
| Durable event/outbox persistence fails | Do not claim that an alert was queued or delivered; raise a notification-system failure condition if possible | Do not create untracked duplicate attempts; use the existing offline contingency | Treat as a critical service/control incident; existing operational procedures apply. Do not pause SLA or escalation clocks. |

`T+1`, `T+5`, and `T+15` mean retries one, five, and fifteen minutes after the initial failed attempt. Cross-channel fallback is attempted immediately, not after the retry window. After the T+15 retry fails, stop automated retries for that event, keep the failure visible, and leave the case on the offline contingency path where required. Do not introduce SMS, personal email, chat, or another unapproved channel.

### Recovery and duplicate handling

- On channel recovery, retry only still-actionable notification events using their original event IDs. Deduplicate by event ID and milestone so recovery cannot create duplicate alerts, acknowledgement timers, SLA breaches, or escalation transitions.
- If a milestone is acknowledged/completed in the workbench before a retry is sent, cancel queued retries/reminders for that milestone and mark them **“cancelled — no longer actionable.”** Preserve prior attempts and cancellation reason in the audit history. Do not cancel unrelated active SLA timers.
- If an alert is retried after the associated priority has changed, render current priority/cutoff context in the notification while preserving the original triggering event and event ID. Do not downgrade priority automatically.
- Acknowledgement is recorded only through explicit workbench acceptance. When the workbench is down, follow the existing offline contingency; record the offline action in the workbench after service recovers, preserving the actual action time and later entry time separately.
- Delivery status and acknowledgement status must be distinct: **queued**, **dispatch attempted**, **accepted/delivered or failed** per channel, **acknowledged in workbench**, and **SLA milestone completed** are separate states.

### User-facing error states

Show a concise, actionable workbench status, for example:

- `Workbench alert delayed — secure email fallback attempted; SLA clock continues.`
- `Workbench unavailable — use existing offline contingency; email is alert-only.`
- `Email delivery failed — workbench alert remains active; retry scheduled.`
- `Both notification channels unavailable — offline contingency required.`
- `Notification retries exhausted — delivery failure remains open for operational follow-up.`

Do not tell a user that a recipient was notified unless the channel reports the configured successful dispatch/delivery state. Distinguish provider acceptance from confirmed delivery where the email service supports that distinction.

## Open validation items

## Production and remaining validation items

The following items do not block the bounded interview MVP, but must be resolved or validated before an operational pilot:

- Confirm authoritative sources and freshness expectations for each evidence field, and define the operational source and exact criteria for verified closure.
- Validate the illustrative P1–P4 cutoff bands, staffed support window, response targets, market calendars, and desk procedures with operations stakeholders. The current values are demo policy, not an institutional SLA.
- Set exposure and client-impact override thresholds and tie-breaking rules for cases sharing a priority.
- Validate the cause taxonomy, deterministic partial-credit rubric, and provisional score bands against operations-reviewed cases before treating them as production policy.
- Define the permitted next-step catalogue and escalation routing triggers by exception type, urgency, exposure, or client impact. The missed-SLA recipient sequence in Sections 8–9 is already defined for the demo.
- Validate baseline data, denominators, and measurement feasibility before setting numerical outcome targets.
- Validate enterprise email integration, delivery/retention controls, and approved recipient configuration; email remains simulated in the demonstrator.
- Validate durable outbox availability, channel delivery-status semantics, offline-contingency runbooks, and recovery/replay behavior in the institution’s environment. The notification failure policy and terminal automated recipient are defined here; production ownership and operating procedures still require approval.
- Confirm handling rules for duplicates, amended trades, cancellations, partial settlements, and market holidays.
- Before any pilot, complete institution-approved integration, security, records-retention, resilience, monitoring, and operational-readiness reviews.

## Priority 1 policy clarifications — illustrative demo rules

These clarifications resolve open demo-policy questions in this PRD. They are proposed rules for the interview demonstrator, not institution-approved operating policy. If earlier wording conflicts with this section, use this section for the demonstrator. A real pilot requires Operations and control-partner approval.

### Cutoff and staffed-response clocks

The settlement-cutoff clock runs continuously in elapsed time. Analyst and escalation acknowledgement/review SLAs count only staffed-operations minutes on the case’s configured operations calendar and timezone.

For synthetic examples only, use a configured calendar of Monday–Friday, 09:00–17:00 in the case’s operations timezone. Exclude only holidays present in the configured demo calendar. Do not infer a timezone or holiday from the browser, user location, or security identifier. If the timezone, staffed calendar, or relevant market holiday is missing or uncertain, mark the SLA/cutoff as unverified and route the case for operations review.

A P3/P4 staffed-time SLA accumulates only during configured staffed windows. Its due time is the end of the staffed-minute duration on that calendar. A verified cutoff remains a continuous timestamp and may occur outside staffed hours.

If a verified cutoff will occur before the next staffed window, keep the cutoff clock running, raise urgency under the configured cutoff policy, and flag the case for the existing offline/on-call contingency. Do not claim a staffed response target can be met while the team is unavailable. Do not invent an on-call recipient if no approved routing configuration exists.

### Priority increases and active SLAs

A priority increase does not restart an acknowledgement or review clock and never extends its existing deadline. Recalculate the target from the original milestone start using the new priority’s staffed-minute target. Set the active deadline to the earlier of the existing deadline and the recalculated deadline:

`new_due_at = min(existing_due_at, staffed_time_add(milestone_started_at, new_priority_target))`

If the recalculated deadline has already passed, record the breach immediately and start the applicable escalation. A priority downgrade requires analyst confirmation and a recorded reason. It does not erase a previous breach or extend an active deadline.

The cutoff clock and internal response clocks remain separate. A cutoff-driven priority change affects urgency and response expectations; it does not authorize an external message or operational change.

### Missing or unverifiable cutoff

Display `P2 — High (unverified)` as a temporary queue-management default when the cutoff cannot be verified. This is not a statement that the case’s true risk is P2.

The case remains in manual review. Do not generate a normal resolution recommendation or an external-message draft until an analyst verifies the cutoff and the evidence needed for the proposed action. Internal acknowledgement and review clocks still run under the temporary P2 target. If available authoritative evidence shows that a cutoff has passed and the case is still actionable, provisionally raise it to P1 and require analyst review.

### Deferred trade lifecycle cases

The following cases do not enter normal automated resolution in this demonstrator. Flag them and route them for manual review:

- Possible duplicate cases: show the matching reference and preserve both records. Do not auto-merge or suppress either case solely on a fuzzy match.
- Amended or cancelled trades: preserve the original record and its audit history. Do not overwrite it. Require an authoritative amendment/cancellation event and analyst review before relinking or changing case status.
- Partial settlements: show settled and remaining quantities separately when authoritative data is available. Keep the case open for the residual amount; do not mark it resolved based only on a partial event.
- Market holidays or uncertain settlement calendars: require the configured authoritative market calendar. If it is missing or conflicts with the case data, hold for operations verification.
- Cases past cutoff: raise urgency if still actionable. If actionability is uncertain or the case is no longer actionable, hold for an accountable human owner. Never auto-close because time has passed.

These are safe demo boundaries, not final policy for a live processing environment.

### Source authority, mismatches, and manual review

A difference between records is not automatically a supported cause. A mismatch can proceed to analyst confirmation only when the records are traceable, the relevant field comparison is explicit, and the field-level source of authority is identified.

If a material value is disputed and its authoritative source is unknown, classify the observed difference as an unresolved discrepancy, not as a confirmed cause. Raise urgency independently when cutoff rules require it, but withhold the normal resolution recommendation and any external-message draft until the analyst verifies the source. The evidence-quality total cannot override this hard stop.

### Evidence-quality score rules

The score is a deterministic evidence-quality heuristic from 0 to 100. It is not a probability of correctness, model confidence, or permission to act. The language model does not calculate or modify it. Sum four equally weighted checks, each scored 0, 15, or 25:

| Component | 25 points | 15 points | 0 points |
|---|---|---|---|
| Required-field completeness | All nine required case fields are present, valid, and category-appropriate. | Exactly one non-critical required field is missing or invalid. | A critical field is missing/invalid, or two or more non-critical fields are missing/invalid. Critical fields are reference ID, exception category, security identifier, intended settlement date, and detected/received timestamp. |
| Source reliability | Every material fact has a traceable source ID, source timestamp, and configured source-to-field authority. | Sources are traceable, but field-level authority for one material value is not established. | A material source is absent, untraceable, or not an approved source for the field. |
| Cross-record agreement / bounded discrepancy | Relevant records agree, or a supported in-scope mismatch is explicitly bounded and the authoritative value is known. | The discrepant values and source references are visible, but authority for a material value is unresolved. | Records cannot be compared, the conflict is unbounded, or source values cannot be tied to the same case/trade. |
| Freshness | All relevant dynamic records are within the applicable freshness window, and static/reference data is effective for the trade date. | A non-decisive source is outside its preferred window while the authoritative source remains fresh. | A decisive source is stale/missing, or freshness cannot be established. |

For this demo, dynamic settlement, instruction, and utility-status records are fresh for 15 minutes in P1/P2 and 60 minutes in P3/P4. Static/reference records must be effective for the relevant trade/settlement date and not superseded. If priority is unverified, do not assume the less restrictive window; hold for analyst verification. These thresholds are illustrative and must be calibrated with Operations before a pilot.

Any missing critical field, unsupported exception type, stale/missing decisive source, unresolved material source-authority conflict, or unverified cutoff is a hard stop regardless of total score. A hard stop routes to manual review and blocks normal resolution recommendations and external-message drafts.

| Score | Display band | Behavior |
|---:|---|---|
| 80–100 | High evidence quality | Show the proposed triage for analyst review; never auto-approve. |
| 60–79 | Medium evidence quality | Show the evidence gaps and require analyst review; apply any hard stop independently. |
| 0–59 | Low evidence quality | Withhold the normal resolution recommendation and route to manual review. |

The UI must show each component, its points, and its reason. Never display only the total.

### Message approval and post-approval responsibility

The analyst selects the recipient and channel. Before approval, the workflow must verify that the selected recipient is eligible for the case and message type under the configured role/recipient allowlist. If the recipient is missing, unauthorized, or inconsistent with the case, block approval and show the reason.

In this demonstrator, approval changes only the simulated draft state. No email, workbench notification, or counterparty message is sent. The analyst remains responsible for any later sending through an institution-approved process outside the demonstrator. An approval applies only to the exact reviewed draft; any material edit requires a new approval.

A delivery attempt, delivery receipt, analyst note, or sent message is not proof of operational resolution. Closure requires an authoritative operational status event and a recorded source reference.
