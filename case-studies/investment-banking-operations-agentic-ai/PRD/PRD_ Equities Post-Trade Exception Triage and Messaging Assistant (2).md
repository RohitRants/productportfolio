# PRD: Equities Post-Trade Exception Triage and Messaging Assistant

**Status:** Draft — iteratively developed  
**Product type:** Demonstrable MVP / interview case study  
**Initial scope:** Equities settlement fails and trade-confirmation mismatches

> This draft captures confirmed product decisions only. It does not imply integration with live bank systems or autonomous execution.

## 1. Target users

### Primary user: Equity Post-Trade Operations Analyst

The analyst uses the workbench to review eligible settlement fails and trade-confirmation mismatches, inspect the evidence assembled for each case, assess the agent’s classification and priority, choose a recommended next step, and review or edit a proposed resolution-message draft.

The analyst remains accountable for selecting the recipient and communication channel and approving every outbound message. The analyst also determines whether the evidence is sufficient to proceed, requires correction, or should be escalated.

### Secondary user: Operations Team Lead

The team lead oversees the queue, reviews urgent or escalated cases, and supports consistent handling across analysts. The exact supervisory actions, dashboard requirements, and escalation authority remain to be defined in a later PRD section.

## 2. Entry points

### MVP entry: simulated import or manual case creation

For the demonstrable MVP, cases enter through a simulated exception-file import or manual case creation. The MVP does not connect to production trade, settlement, matching, messaging, or reference-data systems.

The entry experience should make the source and simulated nature of the case clear. An imported or manually created case should be available for eligibility checks before it is presented as ready for agent-assisted triage.

### Later-state integrations (not MVP commitments)

Potential future entry points may include exception feeds from trade/settlement platforms or matching utilities. The systems, integration method, permissions, and operational data contracts have not yet been selected and must not be assumed in the MVP.

## 3. Eligible case criteria

A case is eligible for agent-assisted triage when all of the following are true:

1. It is an **equity settlement fail** or **equity trade-confirmation mismatch** within the agreed MVP taxonomy.
2. It has a usable unique trade or case reference ID.
3. It contains enough information to assess urgency and, where relevant, compare records.
4. It includes the minimum case fields below, or any missing category-specific information is explicitly identified and the case is held for manual review rather than treated as fully triageable.

### Minimum case fields

- Trade or reference ID
- Exception category
- Security identifier
- Counterparty
- Quantity
- Trade date
- Intended settlement date
- Current status
- Detected or received timestamp

The MVP should show missing or invalid required information to the analyst and explain why the case cannot proceed through normal agent-assisted triage. The agent must not silently infer missing facts.

### In-scope exception taxonomy

**Settlement fails:** the starter cause taxonomy includes late or missing instruction, SSI mismatch, insufficient securities or cash, and counterparty or venue issue.

**Trade-confirmation mismatches:** the starter comparison fields include quantity, price, trade date, settlement date, counterparty, and security identifier.

The taxonomy is intentionally limited for the MVP. Cases with an unsupported or unclear exception type should be marked out of scope or routed for manual review; the agent should not force-fit them into a supported category.

### Ineligible or deferred cases

A case should not enter normal agent-assisted triage when it is outside the two MVP categories, is not an equity case, lacks a usable reference ID, or lacks required information needed to assess the case safely. Such cases should be visibly held for manual review, with the reason recorded. The exact handling of duplicates, amended trades, cancellations, partial settlements, market holidays, and cutoff exceptions remains open for later validation.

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

The operations team lead handles escalations; mandatory second approval is not required for routine message drafts in the MVP. Escalation triggers and ownership by case type, urgency, or exposure remain to be defined. The assigned analyst remains the approver for messages unless an escalation policy established later requires otherwise.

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
| **Straight-through resolution (STP) rate** | Eligible cases resolved without additional manual investigation or rework beyond required analyst triage confirmation and per-message approval, divided by all eligible cases | Measures workflow automation while acknowledging mandatory control checkpoints; it does not mean “no human touch” |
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
- Urgency bands once cutoff rules are defined.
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

## Open validation items

- Confirm the authoritative sources and freshness expectations for each evidence field.
- Validate the illustrative cutoff bands, staffed support window, and response targets with operations and applicable market/desk procedures before operational use.
- Define the exposure and client-impact override thresholds, and tie-breaking when multiple cases share a priority.
- Validate team-lead acknowledgement ownership and notification delivery channels; the demonstrator uses in-workbench alerts only unless otherwise specified.
- Validate the cause taxonomy and the partial-credit rubric with operations reviewers.
- Test provisional score bands and equal weighting against reviewed cases; set production policy only after review.
- Define supported next-step actions, escalation owners/triggers, and authoritative closure evidence.
- Validate baseline data and then agree numerical success targets.
- Confirm handling rules for duplicates, amended trades, cancellations, partial settlements, and market holidays.
