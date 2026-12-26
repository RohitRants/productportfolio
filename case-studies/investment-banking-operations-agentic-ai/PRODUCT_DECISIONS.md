# Product decisions and validation plan

## Problem hypothesis

**Hypothesis, not validated user research:** Equity post-trade operations analysts may spend avoidable time assembling evidence across records, comparing trade confirmations, deciding which breaks need attention first, and coordinating follow-up. Fragmented or stale evidence and cutoff pressure may make prioritization and handoffs harder.

This case study has not been validated through interviews with post-trade operations users or access to workflow data. It makes no measured claim about current handling time, break volumes, losses, error rates, or addressable savings.

## Target user and job

The initial user is an equity post-trade operations analyst handling settlement fails and trade-confirmation mismatches. The hypothesized job is: “Help me understand what is known about this break, what is missing, and what safe next step should happen before a relevant cutoff—without taking operational authority away from me.”

The operations team lead is a secondary user responsible for queue oversight and missed-response escalation. Operations, risk/control, technology, data governance, and model-risk partners would need to validate policy and deployment choices before a pilot.

## Chosen MVP and deliberate exclusions

The concept is limited to synthetic equities cases in two exception categories. The walkthrough demonstrates case intake, deterministic field comparison, evidence-quality scoring, a bounded interpretation, analyst triage confirmation or hold, simulated message-draft approval, and closure only after a synthetic authoritative-status event.

The demo has no LLM or API call. Summaries and drafts are fixed synthetic examples. No production data, identity, workbench, secure enterprise email, settlement, matching, or reference-data integration is present. It cannot send messages or change books and records, settlement instructions, or funds.

## Why use AI in a bounded workflow?

Deterministic rules are the better fit for required fields, explicit field comparisons, score arithmetic, cutoff-policy application, and hard-stop conditions. The proposed model contribution is narrower: summarize visible records, explain a supported cause in plain language, and draft a message grounded in supplied facts. The model would not set a numeric score, change policy priority, choose recipients, approve messages, or close cases.

A sequential workflow is proposed because each step has a distinct contract: validate input, compare and organize evidence, offer an interpretation, apply deterministic policy, request analyst judgment, then prepare a draft only when permitted. The sequence makes it possible to stop at missing or contradictory evidence and to audit which result came from rules, model interpretation, or a human decision. The demo illustrates this boundary; it does not implement an agent orchestrator or model calls.

## Safe fallback behavior

- Missing required fields, unsupported causes, stale or absent sources, or material uncertainty should produce an explicit hold reason and manual-review path.
- Model timeout, malformed output, missing evidence references, or disagreement with deterministic rules should withhold the model-assisted recommendation and preserve the case for human review.
- A high evidence-quality score cannot override a hard-stop rule or approve an action.
- A recipient and channel are chosen by the analyst. A draft approval in the demonstrator is only an approval-state simulation; nothing is dispatched.
- Case closure requires an authoritative operational status. An analyst note, recommendation, or message alone is not closure.

## Product decisions and trade-offs

| Decision | Choice for this case | Cost accepted | Evidence that could change it |
|---|---|---|---|
| Initial scope | Equities settlement fails and confirmation mismatches | Excludes other products and break types | User research shows one category is much more frequent, less actionable, or materially different in data/control needs |
| Autonomy | Assist investigation and coordination; retain analyst confirmation and per-message approval | More human steps and potentially slower throughput | Controlled evaluation and control-partner approval support a narrower, reversible automation step |
| Priority | Cutoff proximity leads; validated impact signals may raise urgency | May miss risks not represented by cutoff data | Reviewed historical cases show a different leading signal better predicts harmful delay |
| Evidence score | Four transparent, equally weighted checks; hard stops override aggregate | Equal weights and bands are illustrative; aggregate may imply false precision | Analysts find the score unhelpful, or reviewed cases support calibrated and actionable bands |
| Closure | Require authoritative operational status | Closure integration is outside the demo | Pilot discovery identifies the institution's source of record and event contract |
| Channels | No real outbound sending in demo | Cannot validate deliverability or response rates | Approved sandbox integration becomes available with identity, audit, and security controls |

## Discovery questions

Ask analysts, team leads, and control partners for examples rather than asking whether they “like AI.”

1. Walk me through the last settlement fail or confirmation mismatch you resolved. Which steps consumed your active time, and which were waiting on other parties?
2. Where do you find the records needed to understand a break? Which sources are authoritative for each field, and how do you detect stale data?
3. How do you decide which case to work next? Which cutoff, client, exposure, or operational signals change that order?
4. Which causes are common and distinguishable from the records available at intake? Which cases should always bypass automation?
5. What evidence must be visible before you trust a proposed cause or next step? What is a clear reason to override or hold it?
6. How are messages drafted, approved, and sent today? Which errors would be materially harmful, and which edits are routine?
7. What event proves a break is resolved? Which system records it, and how do handoffs or partial outcomes affect closure?
8. What queue, notification, and escalation controls already exist? Where do they fail, and what new alerting would create noise?
9. Which measures can the team produce reliably today: detected time, active touch time, assignment, acknowledgement, and authoritative closure? How are exclusions recorded?
10. Who owns cutoff calendars, staffing calendars, escalation thresholds, approved templates, source access, and control sign-off?

## Assumptions that should change the design if disproved

- Analysts can access enough source records to make evidence assembly useful.
- A narrow set of break types can be classified from visible records without inventing facts.
- Cutoff proximity is an acceptable leading urgency signal for this workflow.
- The proposed analyst checkpoints fit current accountability and do not add unnecessary workflow friction.
- A reliable authoritative closure event can be identified for pilot measurement.
- Message drafting is a meaningful user task and not already handled well by existing tools or templates.

## Pilot measurement approach

The primary proposed outcome is median time from detected/received time to authoritative verified closure, reported separately by exception type and urgency. Supporting measures are analyst active handling time and the straight-through processing (STP) rate under the PRD's stated definition. STP includes the required analyst triage confirmation and per-message approval; it does not mean “no human touch.” Before setting targets, verify timestamp provenance and eligibility rules, establish a comparable baseline, review sample quality, and account for external waiting time.

Diagnostic measures include classification and routing quality, manual-review and override reasons, material message-edit rate, backlog aging, and cutoff outcomes. Hard release guards include zero unauthorized outbound messages, zero agent-initiated operational changes, and complete audit records. A single efficiency metric cannot override a control failure.

The synthetic evaluation set in [`evaluation/synthetic-cases.json`](./evaluation/synthetic-cases.json) is a scenario specification, not bank data or evidence of model performance. Its expected outcomes are release-gate examples only.
