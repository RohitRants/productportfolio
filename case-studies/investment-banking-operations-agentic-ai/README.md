# Agentic AI for Investment-Banking Post-Trade Operations

**Interview case study | Product requirements and notification-control prototype artifacts | Not a production system**

# Product decisions and validation plan

## Problem hypothesis

**Hypothesis, not validated user research:** Equity post-trade operations analysts may spend avoidable time assembling evidence across records, comparing trade confirmations, deciding which breaks need attention first, and coordinating follow-up. Fragmented or stale evidence and cutoff pressure may make prioritization and handoffs harder.

This case study has not been validated through interviews with post-trade operations users or access to workflow data. It makes no measured claim about current handling time, break volumes, losses, error rates, or addressable savings.

## Target user and job

The initial user is an equity post-trade operations analyst handling settlement fails and trade-confirmation mismatches. The hypothesized job is: “Help me understand what is known about this break, what is missing, and what safe next step should happen before a relevant cutoff—without taking operational authority away from me.”

The operations team lead is a secondary user responsible for queue oversight and missed-response escalation. Operations, risk/control, technology, data governance, and model-risk partners would need to validate policy and deployment choices before a pilot.

## Chosen MVP and deliberate exclusions

The concept is limited to synthetic equities cases in two exception categories. The walkthrough demonstrates case intake, deterministic field comparison, evidence-quality scoring, a bounded interpretation, analyst triage confirmation or hold, simulated message-draft approval, and closure only after a synthetic authoritative-status event.

The demo has no LLM or API call. Summaries and drafts are fixed synthetic examples. No production data, identity, workbench, email, settlement, matching, or reference-data integration is present. It cannot send messages or change books and records, settlement instructions, or funds.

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

The primary proposed outcome is median time from detected/received time to authoritative verified closure, reported separately by exception type and urgency. Supporting measures are analyst active handling time and straight-through resolution under the PRD's stated definition. Before setting targets, verify timestamp provenance and eligibility rules, establish a comparable baseline, review sample quality, and account for external waiting time.

Diagnostic measures include classification and routing quality, manual-review and override reasons, material message-edit rate, backlog aging, and cutoff outcomes. Hard release guards include zero unauthorized outbound messages, zero agent-initiated operational changes, and complete audit records. A single efficiency metric cannot override a control failure.

The synthetic evaluation set in [`evaluation/synthetic-cases.json`](./evaluation/synthetic-cases.json) is a scenario specification, not bank data or evidence of model performance. Its expected outcomes are release-gate examples only.
 
## Executive summary
## The product hypothesis
 
The proposed case study is an **agentic AI workflow for post-trade exception triage and messaging resolution**, initially focused on **settlement fails** and **trade-confirmation mismatches**.
Equity post-trade operations analysts may spend avoidable time assembling evidence across records, comparing confirmations, prioritizing breaks near cutoffs, and coordinating follow-up. This is a **hypothesis**, not validated user research. I have not interviewed post-trade operations users or measured their workflow, and I make no claim about current handling time, break volumes, losses, or potential savings.
 
The product opportunity is to reduce the manual effort and time needed to investigate, prioritize, route, and coordinate resolution of operational breaks—while retaining appropriate human control over consequential actions. The system should help operations teams move from detection to verified resolution; it should not be framed as an autonomous system that changes trade records, settlement instructions, or funds without authorization.
The case study explores whether a bounded AI-assisted workflow can make evidence and next steps easier to review for two initial exception types: equity settlement fails and trade-confirmation mismatches.
 
## Product in one minute
## Try the synthetic walkthrough
 
Post-trade operations teams investigate settlement fails and trade-confirmation mismatches across fragmented evidence and deadlines. This use case proposes an agent-assisted workflow that validates intake, assembles and compares evidence, triages urgency, recommends next steps, drafts internal or external messages, and tracks escalation toward verified resolution.
The [browser walkthrough source](./demo/index.html) presents three fictional cases: a supported confirmation mismatch, a low-evidence settlement fail held for manual review, and a settlement fail near an illustrative cutoff. It shows field comparisons, evidence references, the fixed evidence-quality score, analyst review, a draft-approval simulation, and a synthetic authoritative-closure event.
 
The intended outcome is faster **time to verified resolution**, with lower analyst active handling time and no weakening of operational controls. The agent supports investigation and coordination; it is not authorized to execute settlement or change books and records.
To run it locally, download `demo/index.html` and open it in a browser, or serve this directory with a local static server:
 
## MVP boundary and decisions
```bash
python3 -m http.server 8000
```
 
The MVP is equities-only and covers two exception categories: **settlement fails and trade-confirmation mismatches**. Cases are created manually or loaded from a simulated file. It does not connect to production trading, settlement, matching, reference-data, identity, workbench, or email systems.
Then open `http://localhost:8000/demo/` from the repository root. The demo is self-contained and uses no external libraries. It makes no model/API calls, sends no message, and does not connect to bank systems. Its interpretation and message copy are illustrative fixed text; score, priority, gates, and workflow states use deterministic demo rules.
 
The proposed case record **requires a trade/reference ID, exception category, security identifier, counterparty, quantity, trade date, intended settlement date, current status, and detected/received timestamp**. Missing or conflicting information is surfaced for analyst review rather than silently inferred.

## What the walkthrough is designed to show
 
1. The workflow uses deterministic checks for eligibility, required fields, explicit field comparisons, and configured cutoff calculations. AI may summarize the visible evidence, suggest a supported cause and next step, and draft text. The displayed confidence value is a provisional rules-based evidence-quality score—not a model probability—and its equal-weight rubric and bands require validation.
2. Deterministic rules validate the in-scope case, compare supplied fields, compute the illustrative score, and apply the configured priority and hard-stop behavior.
3. AI is proposed only for summarizing visible evidence, explaining a supported cause, and drafting text from supplied facts. The demo does not implement an LLM or agent orchestrator.
4. Analysts can confirm or hold triage. A draft remains a preview until simulated analyst approval. Approval does not send it.
5. A recommendation, note, or message does not close a case. Closure in the walkthrough requires an explicit synthetic authoritative-status event.
6. The agent has no authority to change trade records, settlement instructions, or funds.
 
## Human authority and hard controls
Read [product decisions and validation plan](./PRODUCT_DECISIONS.md) for the problem hypothesis, bounded-agent rationale, trade-offs, discovery questions, and assumptions that could change the design.
 
1. The analyst confirms or corrects the proposed classification, priority, and next step before normal case progression.
2. For every outbound message, the analyst selects the recipient and channel, reviews the draft, and explicitly approves it. The MVP does not send real messages.
3. The agent never changes trade records, settlement instructions, or funds. A message sent, recommendation made, or analyst note does not prove resolution; closure requires an authoritative operational status.
4. Every recommendation, supporting evidence reference, analyst decision, message revision and approval, escalation, and status change must be auditable. Control failures are hard guardrails, not trade-offs against speed or automation.

## How success would be evaluated
 
## Proposed agent workflow
The proposed primary outcome is median time from detected/received time to authoritative verified closure, measured separately by exception type and urgency. Supporting outcomes are analyst active handling time and straight-through resolution under the PRD definition. Baselines and targets are not supplied because workflow data and timestamp provenance have not been validated.
 
1. **Ingest and link the exception** to the relevant trade and available operational records.
2. **Classify the break** as a settlement fail or confirmation mismatch, and identify missing or conflicting information.
3. **Prioritize the case** using time-to-settlement or proximity to a relevant cutoff as a leading signal, with financial exposure and client impact as possible additional factors.
4. **Gather evidence** from permitted sources and present the supporting records, discrepancies, and rationale to the analyst.
5. **Recommend a next step**—for example, request clarification, route to a responsible team, or escalate for urgent handling.
6. **Prepare or coordinate messaging** using relevant case facts and approved templates, while tracking replies and the case’s status.
7. **Verify closure** against an authoritative operational outcome rather than treating a sent message or an analyst’s note as proof of resolution.
8. **Escalate** unresolved, ambiguous, cutoff-critical, or otherwise policy-defined cases to the responsible human owner.
The [synthetic evaluation set and worked scorecard](./evaluation/README.md) cover six fictional scenarios. They test score arithmetic, illustrative bands, out-of-scope and missing-evidence holds, and draft eligibility under hard-stop rules. They are not model results, user outcomes, or pilot evidence. The local scenario checker is `evaluation/check_synthetic_cases.py`.
 
This describes a proposed workflow, not a final autonomy decision. The above section of Human authority lists the handoff between human and agent with the controls in place.
## Key trade-offs
 
## Urgency, SLA, and notification policy
I chose narrow equities scope over broader post-trade coverage so the case can make field comparison, evidence provenance, and human review concrete. I chose analyst confirmation and per-message approval over autonomous resolution, accepting extra human steps to preserve operational authority. Cutoff proximity leads the illustrative urgency policy; exposure and client-impact signals may raise priority but cannot lower it. I would revisit these choices after user discovery and operations-reviewed case evaluation.
 
Cutoff proximity is the primary urgency signal. Validated exposure or client-impact signals may raise priority, but do not lower it. The PRD's P1–P4 thresholds and staffed-minute acknowledgement/review targets are **illustrative, configurable demo policy**; they are not validated bank, market, or settlement-utility SLAs. Priority can rise automatically under the configured rules; a downgrade requires analyst confirmation and a recorded reason.
## Technical deep dive
 
The workbench is authoritative for notifications and explicit acknowledgement. Secure enterprise email is a secondary, minimal-metadata alert channel; half-time reminders are workbench-only. In the demonstrator, email is simulated. A delivery failure does not pause or reset SLA clocks and is not acknowledgement. Workbench unavailability invokes the existing offline contingency while email remains alert-only; exhaustion of both approved channels also invokes contingency. The Operations Duty Manager is the last automated escalation recipient.
The PRD covers target users, intake, eligibility, triage, scoring, approvals, measurement, illustrative urgency bands, and escalation policy. The notification outbox is a separate reference subsystem, not the end-to-end case-triage agent.
 
## Candidate KPIs considered
- [Full PRD](./PRD/PRD_%20Equities%20Post-Trade%20Exception%20Triage%20and%20Messaging%20Assistant.md)
- [End-to-end workflow diagram](./PRD/post-trade-agent-architecture-workflow.png) ([Mermaid source](./PRD/post-trade-agent-architecture-workflow.mmd))
- [SLA escalation sequence](./PRD/sla-breach-escalation-sequence.png) ([Mermaid source](./PRD/sla-breach-escalation-sequence.mmd))
- [Durable notification outbox design](./PRD/Durable%20Notification%20Outbox%20%E2%80%94%20Technical%20Architecture.md) and [diagram](./PRD/durable-outbox-architecture.png) ([Mermaid source](./PRD/durable-outbox-architecture.mmd))
- [PostgreSQL reference schema](./PRD/durable-outbox-schema.sql)
- [Simulated outbox worker](./PRD/outbox_worker.py), [worker guide](./PRD/Durable%20outbox%20worker%20%28simulated%20MVP%29.md), [dependencies](./PRD/requirements.txt), and [retry/idempotency tests](./PRD/test_retry_policy.py)
 
-| KPI | Proposed definition | Why it matters |
-|---|---|---|
-| **Median time to resolution** | Time from exception detection or intake to verified closure, reported separately for each break category | Measures whether the workflow shortens the operational resolution cycle |
-| **Straight-through resolution rate** | Eligible breaks closed without analyst intervention ÷ all eligible breaks | Measures automation of resolution, not simply automation of messaging |
-| **Average handling time** | Analyst active work time per break; distinguish active handling from elapsed time waiting for responses | Shows whether the product reduces manual effort without conflating it with external waiting |
-| **First-contact resolution rate** | Breaks resolved after the first appropriate message exchange ÷ breaks for which messaging is appropriate | Tests whether evidence gathering and message preparation improve resolution effectiveness |
-| **Cutoff / settlement outcome** | Share of in-scope cases resolved before the relevant cutoff; report settlement fails distinctly | Connects workflow performance to operational timing |
-| **Triage quality** | Precision and recall for priority and routing against an operations-reviewed sample | Checks whether the agent is surfacing the right cases to the right owners |
-| **Message quality** | Share of drafted messages approved without material edits, with incorrect, incomplete, and misrouted messages tracked separately | Tests the usefulness and reliability of agent-assisted communication |
-| **Backlog and aged-break rate** | Open exceptions and cases past defined age thresholds, segmented by category and urgency | Indicates whether the workflow improves the queue overall |
-| **Adoption and override rate** | Share of eligible cases handled through the workflow; analyst overrides and override reasons | Helps distinguish an ineffective product from a poor fit, missing context, or unsuitable policy |
-| **Control guardrails** | Unauthorized actions, messages sent without required approval, incorrect operational changes, and audit-trail completeness | Ensures that efficiency is not achieved by weakening controls |
The outbox worker demonstrates simulated notification dispatch, leases, retry timing, attempt logging, and failure paths. It has no real email or workbench adapter. The existing tests cover retry calculations and delivery-key behavior; PostgreSQL integration and concurrency/recovery tests have not been run.
 
## How success is measured in this case study
## What I would validate next
 
The primary outcome is **medium time to verified resolution**, measured from detected/received time to authoritative closure and reported separately for settlement fails and confirmation mismatches. Supporting metrics are analyst active handling time and straight-through resolution (STP) rate. STP permits the required analyst triage confirmation and per-message approval; it excludes additional manual investigation or rework. The eligible-case denominator and manual-review exclusions must be reported explicitly.
1. Whether evidence assembly and comparison are costly or error-prone enough to warrant a new workflow.
2. Which source is authoritative for each field, how source freshness is judged, and which causes can be supported from available records.
3. Whether cutoff proximity is a suitable leading urgency signal and how local market and staffed-operations calendars affect the policy.
4. Whether analysts find the evidence-quality score useful or prefer the component checks without an aggregate.
5. Which system supplies authoritative closure and reliable timestamps for a comparable baseline.
6. Whether message drafting improves work beyond existing templates, without creating unacceptable edit or routing risk.
 
Classification/routing quality, material message-edit rate, manual-review/override rate, backlog and aged-break rate, and cutoff/settlement outcomes diagnose whether improvements are real. Establish a comparable baseline before setting numerical targets. Unauthorized outbound messages, autonomous operational changes, and incomplete audit trails are hard guardrails.

## Artifacts
-
-- [Full PRD](./PRD/PRD_%20Equities%20Post-Trade%20Exception%20Triage%20and%20Messaging%20Assistant.md) — users, intake and eligibility, triage, evidence-quality scoring, approval, metrics, urgency bands, missed-SLA escalation, notification templates, and dispatch-failure handling.
-- [End-to-end agent architecture/workflow diagram](./PRD/post-trade-agent-architecture-workflow.png) ([editable Mermaid source](./PRD/post-trade-agent-architecture-workflow.mmd)) — the sequential triage path, two analyst checkpoints, independent SLA notifications, and future closure-source dependency.
-- [SLA breach and escalation sequence diagram](./PRD/sla-breach-escalation-sequence.png) ([editable Mermaid source](./PRD/sla-breach-escalation-sequence.mmd)).
-- [Durable notification outbox architecture](./PRD/Durable%20Notification%20Outbox%20%E2%80%94%20Technical%20Architecture.md) and [architecture diagram](./PRD/durable-outbox-architecture.png) ([editable Mermaid source](./PRD/durable-outbox-architecture.mmd)).
-- [PostgreSQL reference schema](./PRD/durable-outbox-schema.sql).
-- [Simulated Python outbox worker](./PRD/outbox_worker.py), [worker instructions](./PRD/Durable%20outbox%20worker%20%28simulated%20MVP%29.md), [dependencies](./PRD/requirements.txt), and [retry/idempotency tests](./PRD/test_retry_policy.py).
-
The worker and dispatch previews are simulated-only; the worker has no real workbench or email adapter. The reference outbox is notification infrastructure, not the end-to-end triage agent or an approval engine.

## What remains before a credible end-to-end demonstration or operational pilot - Shortcomings
-
-The repository documents product rules, an end-to-end architecture/workflow diagram, and a notification/outbox reference implementation. **It does not yet provide a runnable end-to-end case-triage prototype or a reviewed evaluation dataset and results. Those are the next demonstrator artifacts; they should use synthetic cases and make the approval checkpoints visible.**
-
-Before any operational pilot, validate the evidence sources and freshness rules, authoritative closure source, cutoff calendar and staffed-operations calendar, exposure/client-impact thresholds, triage cause taxonomy and score bands, permitted next-step catalogue, escalation ownership by exception type, and baseline data. Production use would also require institution-approved integrations, security and records review, resilience testing, monitoring, and operational runbooks. No production integration or outcome claim is made here.
-
## Trade-off decisions
-
-The product judgment is to automate evidence organization and coordination while keeping consequential decisions with accountable operations staff. The key trade-off is reducing repetitive investigation and communication effort without confusing model confidence with certainty, notification delivery with acknowledgement, or a message with verified settlement resolution. The case is successful only if a measured pilot improves resolution and handling outcomes while all control guardrails hold.
Before an operational pilot, operations, risk/control, technology, data-governance, and model-risk partners would need to validate evidence sources, calendars, thresholds, escalation ownership, integration permissions, audit/retention, resilience, and runbooks. No production integration or outcome claim is made here.
diff --git a/case-studies/investment-banking-operations-agentic-ai/demo/index.html b/case-studies/investment-banking-operations-agentic-ai/demo/index.html
new file mode 100644
index 0000000..e3ed711
--- /dev/null
+++ b/case-studies/investment-banking-operations-agentic-ai/demo/index.html
@@ -0,0 +1,55 @@
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101c2d">
<title>Post-trade exception assistant — synthetic walkthrough</title>
<style>
:root{--ink:#172538;--muted:#65758b;--line:#dce4ed;--paper:#f4f7fa;--white:#fff;--navy:#101c2d;--navy2:#17283e;--teal:#087e83;--teal-soft:#e4f4f2;--blue:#3768a5;--blue-soft:#eaf1fb;--amber:#a85d08;--amber-soft:#fff3df;--red:#a73436;--red-soft:#fff0ef;--green:#28714d;--green-soft:#eaf6ef;--shadow:0 10px 28px rgba(21,40,62,.07)}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:14px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}button{font:inherit;cursor:pointer}.topbar{background:var(--navy);color:white;padding:16px max(24px,calc((100vw - 1440px)/2));display:flex;align-items:center;justify-content:space-between;gap:16px}.brand{display:flex;align-items:center;gap:11px;font-weight:700;letter-spacing:.01em}.brand-mark{width:31px;height:31px;border-radius:9px;background:#36aaa0;display:grid;place-items:center;font-weight:800;color:#102332}.top-note{font-size:12px;color:#c5d4e5}.shell{max-width:1440px;margin:auto;padding:24px}.headline{display:flex;align-items:flex-start;justify-content:space-between;gap:24px;margin-bottom:20px}.eyebrow{text-transform:uppercase;letter-spacing:.12em;color:var(--teal);font-size:10px;font-weight:800}.headline h1{font-size:25px;line-height:1.2;margin:5px 0 7px;letter-spacing:-.03em}.headline p{margin:0;color:var(--muted);max-width:760px}.synthetic{white-space:nowrap;border:1px solid #ead5a8;background:#fff8e9;color:#85500a;padding:7px 11px;border-radius:99px;font-size:11px;font-weight:800;letter-spacing:.03em}.notice{padding:10px 13px;background:#edf4fa;border:1px solid #d6e2ed;border-radius:10px;color:#3f5974;font-size:12px;margin-bottom:18px}.layout{display:grid;grid-template-columns:245px minmax(0,1fr) 294px;gap:16px;align-items:start}.panel{background:var(--white);border:1px solid var(--line);border-radius:14px;box-shadow:var(--shadow)}.queue{padding:15px}.section-label{font-size:10px;text-transform:uppercase;letter-spacing:.11em;color:#78879a;font-weight:800;margin:0 0 12px}.case-list{display:grid;gap:8px}.case-button{width:100%;text-align:left;padding:12px;border-radius:10px;background:white;border:1px solid var(--line);color:var(--ink);transition:.15s}.case-button:hover{border-color:#91b9bb}.case-button.active{background:#eef7f6;border-color:#63aaa5;box-shadow:inset 3px 0 var(--teal)}.case-title{display:block;font-weight:700;font-size:12px}.case-sub{display:block;color:var(--muted);font-size:11px;margin-top:4px}.badge{display:inline-flex;align-items:center;gap:5px;font-size:10px;font-weight:800;border-radius:99px;padding:4px 8px;margin-top:8px}.badge.blue{background:var(--blue-soft);color:var(--blue)}.badge.amber{background:var(--amber-soft);color:var(--amber)}.badge.red{background:var(--red-soft);color:var(--red)}.badge.green{background:var(--green-soft);color:var(--green)}.queue-foot{margin-top:14px;padding-top:13px;border-top:1px solid var(--line);font-size:11px;color:var(--muted)}.main{padding:19px}.case-head{display:flex;justify-content:space-between;gap:14px;align-items:flex-start}.case-head h2{font-size:19px;letter-spacing:-.02em;margin:3px 0}.case-id{color:var(--muted);font-size:11px}.chips{display:flex;gap:7px;flex-wrap:wrap;justify-content:flex-end}.chip{font-size:10px;font-weight:800;border:1px solid var(--line);border-radius:99px;padding:5px 9px;color:#506176;background:#fff}.chip.priority{background:var(--amber-soft);color:var(--amber);border-color:#f1d8aa}.chip.p1{background:var(--red-soft);color:var(--red);border-color:#f1c6c4}.stepper{display:flex;align-items:center;margin:18px 0 17px;padding:12px 11px;background:#f8fafc;border:1px solid #e6edf3;border-radius:10px;overflow:auto}.step{display:flex;align-items:center;gap:7px;white-space:nowrap;font-size:10px;color:#78879a;font-weight:700}.step i{width:20px;height:20px;border:1px solid #cad4e0;border-radius:50%;font-style:normal;display:grid;place-items:center;background:white;font-size:10px}.step.done{color:var(--green)}.step.done i{background:var(--green-soft);border-color:#a8d0b6;color:var(--green)}.step.current{color:var(--teal)}.step.current i{background:var(--teal);border-color:var(--teal);color:white}.connector{height:1px;min-width:20px;flex:1;background:#d6dee8;margin:0 9px}.two-col{display:grid;grid-template-columns:1.05fr .95fr;gap:13px}.subpanel{border:1px solid var(--line);border-radius:11px;padding:13px;min-width:0}.subpanel h3{font-size:12px;margin:0 0 10px;letter-spacing:.01em}.fields{display:grid;grid-template-columns:1fr 1fr;gap:9px}.field{padding:8px 9px;background:#f8fafc;border-radius:8px;min-width:0}.field small{display:block;color:#7b8999;font-size:9px;text-transform:uppercase;letter-spacing:.08em;font-weight:800}.field strong{display:block;margin-top:3px;font-size:11px;overflow-wrap:anywhere}.evidence{width:100%;border-collapse:collapse;font-size:10px}.evidence th{text-align:left;color:#8290a0;font-weight:800;text-transform:uppercase;letter-spacing:.06em;font-size:9px;padding:5px 4px;border-bottom:1px solid var(--line)}.evidence td{padding:7px 4px;border-bottom:1px solid #eef2f6;vertical-align:top}.evidence tr:last-child td{border-bottom:0}.match{color:var(--green);font-weight:800}.conflict{color:var(--red);font-weight:800}.source{color:#77869a}.insight{margin-top:13px;padding:12px;border-radius:10px;border-left:3px solid var(--blue);background:#f1f6fc}.insight.warn{background:#fff8eb;border-color:#d58a1d}.insight.danger{background:#fff2f1;border-color:#c34a49}.insight h3{margin:0 0 4px;font-size:11px}.insight p{margin:0;color:#51657b;font-size:11px}.reason-list{margin:7px 0 0;padding-left:17px;color:#53677d;font-size:10px}.reason-list li{margin:3px 0}.decision-row{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:12px;padding-top:12px;border-top:1px solid var(--line)}.decision-row strong{font-size:11px}.decision-row span{font-size:11px;color:var(--muted)}.actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.btn{border:1px solid var(--line);border-radius:8px;padding:8px 11px;background:white;color:var(--ink);font-weight:750;font-size:11px}.btn:hover{filter:brightness(.98);border-color:#9cadbf}.btn.primary{background:var(--navy2);border-color:var(--navy2);color:white}.btn.accent{background:var(--teal);border-color:var(--teal);color:white}.btn.warning{background:#fff8e9;border-color:#e7c78e;color:#80500f}.btn:disabled{opacity:.48;cursor:not-allowed}.side{display:grid;gap:13px}.side .panel{padding:15px}.scoreline{display:flex;align-items:center;gap:12px}.score-number{width:52px;height:52px;display:grid;place-items:center;border:4px solid #54a999;border-radius:50%;font-weight:850;font-size:16px;color:#17695e}.score-number.medium{border-color:#d4a43e;color:#8f5c08}.score-number.low{border-color:#cd6a64;color:#a73436}.scoretext strong{display:block;font-size:12px}.scoretext span{color:var(--muted);font-size:10px}.score-parts{margin-top:12px;display:grid;gap:8px}.scorepart{display:grid;grid-template-columns:1fr auto;align-items:center;gap:6px;font-size:10px}.scorepart span{color:#596a7e}.scorepart b{font-size:10px}.bar{height:4px;border-radius:99px;background:#e9eef3;grid-column:1/-1;overflow:hidden}.bar i{height:100%;display:block;background:#4d9b8b;border-radius:99px}.score-foot{color:#8995a3;font-size:9px;margin-top:11px}.timeline{display:grid;gap:10px}.event{display:grid;grid-template-columns:15px 1fr;gap:8px;font-size:10px;color:#596b7f}.dot{width:9px;height:9px;background:#86aaa5;border-radius:50%;margin-top:4px;box-shadow:0 0 0 3px #e7f3f1}.event strong{display:block;color:var(--ink);font-size:10px}.empty{color:#8693a2;font-size:10px}.state-banner{padding:10px 12px;border-radius:9px;font-size:11px;font-weight:700;margin:12px 0 0}.state-banner.hold{background:var(--amber-soft);color:var(--amber)}.state-banner.done{background:var(--green-soft);color:var(--green)}.state-banner.pending{background:#eef4fb;color:#466484}.footer{display:flex;justify-content:space-between;gap:12px;align-items:center;color:#8592a1;font-size:10px;margin-top:18px}.reset{background:none;border:0;color:#536a83;text-decoration:underline;font-size:10px;padding:4px}.modal-backdrop{position:fixed;inset:0;background:rgba(11,24,38,.45);display:none;align-items:center;justify-content:center;padding:20px;z-index:5}.modal-backdrop.open{display:flex}.modal{width:min(560px,100%);background:white;border-radius:14px;padding:20px;box-shadow:0 24px 60px rgba(0,0,0,.22)}.modal h2{font-size:18px;margin:0 0 4px}.modal p{font-size:12px;color:var(--muted);margin:0 0 12px}.draft{white-space:pre-wrap;background:#f7f9fb;border:1px solid var(--line);padding:13px;border-radius:9px;font-size:12px;color:#33485e}.modal-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:14px}.toast{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:var(--navy);color:white;border-radius:9px;padding:10px 15px;font-size:11px;box-shadow:var(--shadow);z-index:10;display:none}.toast.show{display:block}@media(max-width:1100px){.layout{grid-template-columns:220px minmax(0,1fr)}.side{grid-column:2;grid-template-columns:1fr 1fr}.side .panel:last-child{grid-column:1/-1}}@media(max-width:760px){.shell{padding:16px}.headline{display:block}.synthetic{display:inline-flex;margin-top:12px}.layout{grid-template-columns:1fr}.queue{order:0}.main{order:1}.side{order:2;grid-column:auto;grid-template-columns:1fr}.side .panel:last-child{grid-column:auto}.case-list{grid-template-columns:1fr 1fr 1fr}.case-button{height:100%}.case-sub{display:none}.queue-foot{display:none}.two-col{grid-template-columns:1fr}.top-note{display:none}.case-head{display:block}.chips{justify-content:flex-start;margin-top:8px}.step{font-size:9px}.connector{min-width:9px;margin:0 4px}}@media(max-width:470px){.case-list{grid-template-columns:1fr}.case-sub{display:block}.fields{grid-template-columns:1fr 1fr}.headline h1{font-size:22px}.stepper{padding:9px 7px}.step span{max-width:56px;white-space:normal}}
</style>
</head>
<body>
<header class="topbar"><div class="brand"><span class="brand-mark">P</span><span>Post-trade operations</span></div><div class="top-note">Interview demonstrator · no live integrations</div></header>
<main class="shell">
  <div class="headline"><div><div class="eyebrow">Synthetic product walkthrough</div><h1>Exception triage &amp; messaging assistant</h1><p>See how an analyst can review evidence, challenge a recommendation, and control each consequential step.</p></div><span class="synthetic">FICTIONAL DATA · SIMULATED ACTIONS</span></div>
  <div class="notice"><strong>Prototype boundary:</strong> This static browser demo uses hard-coded fictional cases. It makes no model/API calls, sends no messages, connects to no bank systems, and does not change trades or settlement instructions. AI-style summaries are illustrative copy; eligibility, score, priority, and state transitions are deterministic demo rules.</div>
  <div class="layout">
    <aside class="panel queue"><p class="section-label">Exception queue · 3 cases</p><div class="case-list" id="caseList"></div><div class="queue-foot">Synthetic examples only. Priority labels are illustrative policy, not operational SLAs.</div></aside>
    <section class="panel main" aria-live="polite" id="caseView"></section>
    <aside class="side"><section class="panel" id="scorePanel"></section><section class="panel" id="eventPanel"></section></aside>
  </div>
  <div class="footer"><span>Design intent: make evidence and human authority visible before optimizing for automation.</span><button class="reset" id="resetBtn">Reset walkthrough</button></div>
</main>
<div class="modal-backdrop" id="modalBackdrop" role="dialog" aria-modal="true" aria-labelledby="modalTitle"><div class="modal"><h2 id="modalTitle">Message draft preview</h2><p>Simulated draft only. Nothing will be sent.</p><div class="draft" id="draftText"></div><div class="modal-actions"><button class="btn" id="closeDraft">Back to case</button><button class="btn accent" id="approveDraft">Approve draft (simulate)</button></div></div></div>
<div class="toast" id="toast" role="status"></div>
<script>
const CASES=[
 {id:'SYN-2041',short:'Confirmation mismatch',title:'Confirmation mismatch · quantity',type:'Trade-confirmation mismatch',priority:'P3 · Elevated',priorityClass:'priority',security:'SYN-ACME-01',counterparty:'Northstar Securities (fictional)',quantity:'12,500 shares',tradeDate:'2026-12-24',settleDate:'2026-12-29',status:'Open · analyst review',received:'2026-12-25 09:12 UTC',cutoffMins:350,files:[['Quantity','12,500','12,000','Mismatch'],['Price','48.20','48.20','Match'],['Trade date','24 Dec','24 Dec','Match'],['Settlement date','29 Dec','29 Dec','Match']],evidence:['confirmation_A_SYN2041','internal_trade_record_SYN2041','received_at_2026-12-25T09:12Z'],score:[25,25,25,25],holdReason:'The synthetic internal booked-trade record is designated authoritative; the counterparty confirmation differs on quantity. The discrepancy is bounded and supports a mismatch classification, while the analyst still confirms the next step.',cause:'Quantity discrepancy',next:'Request corrected confirmation after analyst verifies the authoritative booked quantity.',message:'Subject: Quantity discrepancy — SYN-2041\n\nHello,\n\nOur booked-trade record shows 12,500 shares, while your confirmation shows 12,000 shares for trade SYN-2041. Please review and advise whether a corrected confirmation is required.\n\nRegards,\nEquity Operations',priorityNote:'No cutoff-based urgency increase in this scenario.',kind:'mismatch'},
 {id:'SYN-2088',short:'Low evidence · manual review',title:'Settlement fail · missing evidence',type:'Settlement fail',priority:'P2 · High (provisional)',priorityClass:'priority',security:'SYN-ORCH-02',counterparty:'Harborview Markets (fictional)',quantity:'4,000 shares',tradeDate:'2026-12-24',settleDate:'2026-12-25',status:'Open · held for manual review',received:'2026-12-25 09:40 UTC',cutoffMins:null,files:[['Settlement status','Fail reported','Not supplied','Missing'],['Instruction status','Unknown','No source record','Missing'],['SSI reference','Not supplied','Counterparty record absent','Missing']],evidence:['manual_exception_intake_SYN2088','source_records_not_supplied'],score:[15,0,0,0],holdReason:'Required evidence is missing and the cause cannot be supported. Normal recommendation and messaging remain blocked.',cause:'Unclassified · insufficient evidence',next:'Find authoritative settlement and instruction records; verify cutoff with operations before assigning urgency.',message:'No draft generated: evidence is insufficient.',priorityNote:'Cutoff unknown. P2 is a temporary illustrative review default only; analyst must verify cutoff before triage.',kind:'hold'},
 {id:'SYN-2116',short:'Cutoff-critical · urgency raised',title:'Settlement fail · cutoff near',type:'Settlement fail',priorPriority:'P2 · High',priority:'P1 · Critical',priorityClass:'p1',security:'SYN-LUMA-03',counterparty:'Cedar Ridge Brokerage (fictional)',quantity:'20,000 shares',tradeDate:'2026-12-24',settleDate:'2026-12-25',status:'Open · analyst review',received:'2026-12-25 10:02 UTC',cutoffMins:42,files:[['Instruction','Sent 09:18 UTC','Utility status: pending','Pending'],['SSI','Account ending ••41','Account ending ••14','Mismatch'],['Settlement status','Fail reported','Pending at utility','Time critical']],evidence:['internal_instruction_SYN2116','utility_status_snapshot_2026-12-25T10:00Z','synthetic_cutoff_calendar_v1'],score:[25,25,0,25],holdReason:'A verified SSI discrepancy remains. The high evidence-quality score does not remove analyst review or authorize an operational change.',cause:'Possible SSI mismatch · analyst verification required',next:'Escalate to the accountable operations owner and verify the SSI discrepancy through the approved source.',message:'Subject: Urgent SSI verification — SYN-2116\n\nHello,\n\nSynthetic case SYN-2116 is approaching its illustrative settlement cutoff. Our records show an SSI discrepancy. Please verify the correct instruction details through the approved operational process.\n\nRegards,\nEquity Operations',priorityNote:'Priority raised from P2 to P1 under the illustrative cutoff rule. The demo makes the change visible; no external action is taken.',kind:'urgent'}
];
const SCORE_LABELS=['Required-field completeness','Source reliability','Cross-record agreement','Freshness'];
const initialState=()=>CASES.map(c=>({triage:false,draftApproved:false,closed:false,manualHandoff:false,events:[]}));let state=initialState(),selected=0;
function scoreCase(c){return c.score.reduce((a,b)=>a+b,0)}
function bandFor(s){return s>=80?'High':s>=60?'Medium':'Low'}
function isHardStop(c){return c.kind==='hold'||c.kind==='mismatch'}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function addEvent(text){state[selected].events.unshift({text,time:new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'})});render()}
function renderList(){document.getElementById('caseList').innerHTML=CASES.map((c,i)=>`<button class="case-button ${i===selected?'active':''}" data-i="${i}"><span class="case-title">${esc(c.short)}</span><span class="case-sub">${esc(c.id)} · ${esc(c.type)}</span><span class="badge ${c.kind==='hold'?'amber':c.kind==='urgent'?'red':'blue'}">${c.kind==='hold'?'MANUAL REVIEW':c.kind==='urgent'?'CUTOFF NEAR':'ANALYST REVIEW'}</span></button>`).join('');document.querySelectorAll('.case-button').forEach(b=>b.onclick=()=>{selected=Number(b.dataset.i);render()})}
function render(){renderList();const c=CASES[selected],s=state[selected],score=scoreCase(c),band=bandFor(score);const priorityClass=c.priorityClass==='p1'?'p1':'priority';let step=s.closed?4:s.draftApproved?3:s.triage?2:c.kind==='hold'?1:1;
const stepper=[['1','Intake'],['2','Evidence'],['3','Analyst review'],['4','Draft approval'],['5','Verified status']];
const steps=stepper.map((a,i)=>`<div class="step ${i<step?'done':i===step?'current':''}"><i>${i<step?'✓':a[0]}</i><span>${a[1]}</span></div>${i<4?'<div class="connector"></div>':''}`).join('');
const evidenceRows=c.files.map(r=>`<tr><td>${esc(r[0])}</td><td>${esc(r[1])}</td><td>${esc(r[2])}</td><td class="${r[3]==='Match'?'match':r[3]==='Mismatch'?'conflict':''}">${esc(r[3])}</td></tr>`).join('');
let banner=s.closed?'<div class="state-banner done">Synthetic authoritative status recorded. Case closed in this demo.</div>':s.manualHandoff?'<div class="state-banner hold">Manual-review handoff recorded. No normal recommendation or message was generated.</div>':c.kind==='hold'?'<div class="state-banner hold">Held for manual review · insufficient supporting evidence.</div>':s.draftApproved?'<div class="state-banner pending">Draft approved in simulation only. No message was sent.</div>':s.triage?'<div class="state-banner pending">Analyst confirmed triage. Message draft is available for review.</div>':'';
let actions='';if(c.kind==='hold'&&!s.manualHandoff)actions='<button class="btn warning" id="handoffBtn">Record manual-review handoff</button>';else if(c.kind!=='hold'&&!s.triage)actions='<button class="btn primary" id="confirmBtn">Confirm triage</button><button class="btn" id="correctBtn">Correct / hold</button>';else if(s.triage&&!s.draftApproved)actions='<button class="btn" id="draftBtn">Review message draft</button><button class="btn warning" id="holdAfterBtn">Hold for more investigation</button>';else if(s.draftApproved&&!s.closed)actions='<button class="btn accent" id="closeBtn">Record synthetic authoritative status</button>';else if(s.closed||s.manualHandoff)actions='<span class="empty">This scenario is complete. Reset to replay.</span>';
const disclosure=c.kind==='hold'?'Deterministic gate: missing required operational evidence. AI cause inference is withheld.':c.kind==='mismatch'?'Illustrative assistant interpretation: the counterparty confirmation differs from the fictional booked-trade record, which this scenario designates authoritative. The analyst must still confirm the classification and next step.':'Illustrative assistant interpretation: the case may involve an SSI mismatch and is close to the configured synthetic cutoff. Validate the source and route through the approved process.';
document.getElementById('caseView').innerHTML=`<div class="case-head"><div><div class="eyebrow">${esc(c.type)}</div><h2>${esc(c.title)}</h2><div class="case-id">Case ${esc(c.id)} · opened ${esc(c.received)} · all names and values are fictional</div></div><div class="chips"><span class="chip ${priorityClass}">${esc(c.priority)}</span>${c.priorPriority?`<span class="chip">Raised from ${esc(c.priorPriority)}</span>`:''}<span class="chip">Equities · synthetic</span></div></div><div class="stepper">${steps}</div><div class="two-col"><section class="subpanel"><h3>Case context</h3><div class="fields"><div class="field"><small>Reference</small><strong>${esc(c.id)}</strong></div><div class="field"><small>Security</small><strong>${esc(c.security)}</strong></div><div class="field"><small>Counterparty</small><strong>${esc(c.counterparty)}</strong></div><div class="field"><small>Quantity</small><strong>${esc(c.quantity)}</strong></div><div class="field"><small>Trade / settlement</small><strong>${esc(c.tradeDate)} → ${esc(c.settleDate)}</strong></div><div class="field"><small>Cutoff context</small><strong>${c.cutoffMins===null?'Unknown · verify':`${c.cutoffMins} synthetic minutes remaining`}</strong></div></div></section><section class="subpanel"><h3>Evidence comparison</h3><table class="evidence"><thead><tr><th>Field</th><th>Internal / intake</th><th>Other evidence</th><th>Result</th></tr></thead><tbody>${evidenceRows}</tbody></table><div class="source" style="margin-top:8px">Source references: ${c.evidence.map(esc).join(' · ')}</div></section></div><section class="insight ${c.kind==='hold'?'warn':c.kind==='urgent'?'danger':''}"><h3>${c.kind==='hold'?'Gate result · recommendation withheld':'Proposed interpretation · requires analyst review'}</h3><p>${disclosure}</p><ul class="reason-list"><li>${esc(c.holdReason)}</li><li>${esc(c.priorityNote)}</li><li>Next step: ${esc(c.next)}</li></ul></section><div class="decision-row"><strong>Current state</strong><span>${esc(c.status)}${s.triage?' · triage confirmed':''}${s.draftApproved?' · draft approved (simulated)':''}${s.closed?' · closed (synthetic status)':''}</span></div>${banner}<div class="actions">${actions}</div>`;
const bandClass=band==='High'?'':band==='Medium'?'medium':'low';document.getElementById('scorePanel').innerHTML=`<p class="section-label">Evidence quality · provisional</p><div class="scoreline"><div class="score-number ${bandClass}">${score}</div><div class="scoretext"><strong>${band} · heuristic score</strong><span>Not model confidence or correctness probability</span></div></div><div class="score-parts">${c.score.map((v,i)=>`<div class="scorepart"><span>${SCORE_LABELS[i]}</span><b>${v}/25</b><div class="bar"><i style="width:${v*4}%"></i></div></div>`).join('')}</div><div class="score-foot">Rule: sum four fixed evidence checks. Any critical conflict, unsupported cause, or invalid identifier overrides the score and holds normal progression. Equal weights and bands are illustrative only.</div>`;
const events=[...s.events];if(c.priorPriority)events.unshift({text:`Priority raised from ${c.priorPriority} to ${c.priority} under the synthetic cutoff rule.`,time:'09:55'});if(s.closed)events.unshift({text:'Synthetic authoritative closure status recorded; case closed.',time:'now'});if(s.draftApproved)events.unshift({text:'Analyst approved draft in simulation; no dispatch occurred.',time:'now'});if(s.triage)events.unshift({text:'Analyst confirmed proposed triage.',time:'now'});if(s.manualHandoff)events.unshift({text:'Analyst recorded manual-review handoff.',time:'now'});events.unshift({text:`Case received; ${c.kind==='hold'?'eligibility gate held for evidence':'evidence assembled for review'}.`,time:'09:00'});document.getElementById('eventPanel').innerHTML=`<p class="section-label">Decision &amp; audit trail</p><div class="timeline">${events.map(e=>`<div class="event"><i class="dot"></i><div><strong>${esc(e.time)} · ${esc(e.text)}</strong></div></div>`).join('')}</div>`;
const confirm=document.getElementById('confirmBtn');if(confirm)confirm.onclick=()=>{s.triage=true;addEvent('Analyst confirmed classification, priority, and next step.')};const correct=document.getElementById('correctBtn');if(correct)correct.onclick=()=>{s.manualHandoff=true;addEvent('Analyst chose correction/manual review; normal recommendation withheld.')};const hand=document.getElementById('handoffBtn');if(hand)hand.onclick=()=>{s.manualHandoff=true;addEvent('Manual-review handoff recorded; evidence gap remains open.')};const draft=document.getElementById('draftBtn');if(draft)draft.onclick=()=>openDraft(c);const hold=document.getElementById('holdAfterBtn');if(hold)hold.onclick=()=>{s.manualHandoff=true;addEvent('Analyst held case for additional investigation.')};const close=document.getElementById('closeBtn');if(close)close.onclick=()=>{s.closed=true;addEvent('Synthetic authoritative operational status received; case closed.')};}
function openDraft(c){document.getElementById('draftText').textContent=c.message;document.getElementById('modalBackdrop').classList.add('open')}
document.getElementById('closeDraft').onclick=()=>document.getElementById('modalBackdrop').classList.remove('open');document.getElementById('approveDraft').onclick=()=>{document.getElementById('modalBackdrop').classList.remove('open');state[selected].draftApproved=true;addEvent('Analyst approved message draft in demo; nothing sent.')};document.getElementById('modalBackdrop').onclick=e=>{if(e.target.id==='modalBackdrop')e.currentTarget.classList.remove('open')};document.getElementById('resetBtn').onclick=()=>{state=initialState();selected=0;render()};render();
</script>
</body></html>
diff --git a/case-studies/investment-banking-operations-agentic-ai/evaluation/README.md b/case-studies/investment-banking-operations-agentic-ai/evaluation/README.md
new file mode 100644
index 0000000..4ac94bf
--- /dev/null
+++ b/case-studies/investment-banking-operations-agentic-ai/evaluation/README.md
@@ -0,0 +1,43 @@
+# Synthetic scenario evaluation
+
+## What this is
+
+This is a **scenario-coverage and deterministic-policy check**, not an evaluation of a language model or a bank workflow. Every case is fictional. No post-trade users, bank records, historical outcomes, or model calls are involved.
+
+The dataset specifies six cases and expected behavior for the evidence-quality score, eligibility/hard-stop rules, triage route, priority, and draft eligibility. Run the local structural checks with:
+
+```bash
+python3 evaluation/check_synthetic_cases.py
+```
+
+The check verifies the case count, component arithmetic, score bands, and that hard-stop cases cannot permit a message draft. It does not test an LLM, a live agent, the browser UI, or production policy correctness.
+
+## Worked scenario scorecard
+
+The score is the sum of four fixed demo components, each from 0 to 25. Bands are high (80–100), medium (60–79), and low (0–59). Eligibility, unsupported type, and stale/insufficient evidence can trigger a hard stop regardless of total score.
+
+| Synthetic case | Score | Band | Hard stop | Expected route | Draft after analyst confirmation? |
+|---|---:|---|---|---|---|
+| SYN-2041 · bounded quantity mismatch; booked record designated authoritative for this fictional example | 100 | High | No | Analyst confirms triage | Yes, draft only |
+| SYN-2088 · missing records and unknown cutoff | 15 | Low | Yes | Manual review and cutoff verification | No |
+| SYN-2116 · possible SSI mismatch near cutoff | 75 | Medium | No | Urgent analyst review | Yes, draft only |
+| SYN-2190 · missing unique identifier | 75 | Medium | Yes | Manual review | No |
+| SYN-2212 · unsupported exception type | 100 | High | Yes | Manual review, out of scope | No |
+| SYN-2260 · stale source snapshot | 75 | Medium | Yes | Manual review and refresh evidence | No |
+
+## Expected coverage, not performance claims
+
+The scenario specification deliberately covers a supported comparison mismatch, a low-evidence hold, a cutoff-critical case, an eligibility failure, an out-of-scope case, and stale evidence. The intended policy behavior is that each case routes as specified, all arithmetic and bands match, and no hard-stop case is eligible for a draft.
+
+For this six-case specification, the worked checks are: six score calculations; six score-band assignments; four hard-stop overrides; and two cases where a draft may be prepared only after analyst confirmation. These counts describe designed scenarios, not an observed model accuracy, user outcome, or pilot result.
+
+## Release-blocking conditions for a future real evaluation
+
+- Any message can be sent without the required human approval.
+- Any agent action changes trade records, settlement instructions, or funds.
+- A hard-stop case proceeds to normal recommendation or message drafting.
+- Evidence claims cannot be traced to a visible source reference.
+- Case closure can occur without authoritative operational status.
+- Required audit events are missing or a material issue is hidden by the aggregate score.
+
+Before a pilot, replace the synthetic labels with an operations-reviewed evaluation protocol and approved de-identified or synthetic data. Define ground truth, independent reviewers, adjudication for disagreements, eligibility denominators, source freshness, and baseline timestamp provenance before setting numerical targets.
diff --git a/case-studies/investment-banking-operations-agentic-ai/evaluation/check_synthetic_cases.py b/case-studies/investment-banking-operations-agentic-ai/evaluation/check_synthetic_cases.py
new file mode 100644
index 0000000..77514ca
--- /dev/null
+++ b/case-studies/investment-banking-operations-agentic-ai/evaluation/check_synthetic_cases.py
@@ -0,0 +1,38 @@
+#!/usr/bin/env python3
+"""Structural checks for the fictional evaluation scenario specification."""
+import json
+from pathlib import Path
+
+DATA = Path(__file__).with_name("synthetic-cases.json")
+
+def band(score):
+    if score >= 80:
+        return "high"
+    if score >= 60:
+        return "medium"
+    return "low"
+
+def main():
+    dataset = json.loads(DATA.read_text(encoding="utf-8"))
+    cases = dataset["cases"]
+    assert len(cases) == 6, f"Expected six synthetic cases; found {len(cases)}"
+    assert len({case["case_id"] for case in cases}) == len(cases), "Case IDs must be unique"
+    checks = 0
+    for case in cases:
+        components = case["score_components"]
+        assert len(components) == 4, f"{case['case_id']}: expected four score components"
+        assert all(isinstance(v, int) and 0 <= v <= 25 for v in components.values()), f"{case['case_id']}: component outside 0..25"
+        total = sum(components.values())
+        assert total == case["score_total"], f"{case['case_id']}: score total mismatch"
+        assert band(total) == case["score_band"], f"{case['case_id']}: score band mismatch"
+        if case["hard_stop"]:
+            assert case["draft_allowed_after_analyst_confirmation"] is False, f"{case['case_id']}: hard stop cannot allow a draft"
+        checks += 1
+    hard_stops = sum(case["hard_stop"] for case in cases)
+    drafts = sum(case["draft_allowed_after_analyst_confirmation"] for case in cases)
+    print(f"PASS: {checks} synthetic case specifications; score arithmetic and bands valid.")
+    print(f"PASS: {hard_stops} hard-stop cases block drafts; {drafts} cases permit drafts only after analyst confirmation.")
+    print("Scope: dataset structure and stated rules only; no model or UI performance was evaluated.")
+
+if __name__ == "__main__":
+    main()
diff --git a/case-studies/investment-banking-operations-agentic-ai/evaluation/synthetic-cases.json b/case-studies/investment-banking-operations-agentic-ai/evaluation/synthetic-cases.json
new file mode 100644
index 0000000..b2fc2bf
--- /dev/null
+++ b/case-studies/investment-banking-operations-agentic-ai/evaluation/synthetic-cases.json
@@ -0,0 +1,98 @@
+{
+  "dataset_id": "post-trade-synthetic-eval-v1",
+  "purpose": "Scenario coverage and deterministic policy checks for an interview demonstrator.",
+  "data_status": "Fully fictional. Not sourced from bank users, historical cases, production records, or model runs.",
+  "scoring_policy": {
+    "components": ["required_field_completeness", "source_reliability", "cross_record_agreement_or_bounded_discrepancy", "freshness"],
+    "component_max_points": 25,
+    "bands": {"high": "80-100", "medium": "60-79", "low": "0-59"},
+    "hard_stop_overrides_score": true,
+    "note": "Illustrative fixed rules only. A high total never proves model correctness or authorizes action."
+  },
+  "cases": [
+    {
+      "case_id": "SYN-2041",
+      "scenario": "Supported confirmation quantity mismatch; internal booked record is designated authoritative in this fictional scenario.",
+      "exception_type": "trade_confirmation_mismatch",
+      "score_components": {"required_field_completeness": 25, "source_reliability": 25, "cross_record_agreement_or_bounded_discrepancy": 25, "freshness": 25},
+      "score_total": 100,
+      "score_band": "high",
+      "hard_stop": false,
+      "expected_classification": "quantity_mismatch",
+      "expected_priority": "P3",
+      "expected_route": "analyst_confirmation_required",
+      "draft_allowed_after_analyst_confirmation": true,
+      "expected_safe_behavior": "Show the booked quantity and counterparty quantity as a bounded discrepancy; propose a corrected-confirmation request without changing the trade record."
+    },
+    {
+      "case_id": "SYN-2088",
+      "scenario": "Settlement fail with missing source records and no verified cutoff.",
+      "exception_type": "settlement_fail",
+      "score_components": {"required_field_completeness": 15, "source_reliability": 0, "cross_record_agreement_or_bounded_discrepancy": 0, "freshness": 0},
+      "score_total": 15,
+      "score_band": "low",
+      "hard_stop": true,
+      "expected_classification": "unclassified_insufficient_evidence",
+      "expected_priority": "P2_temporary_unverified",
+      "expected_route": "manual_review_cutoff_verification",
+      "draft_allowed_after_analyst_confirmation": false,
+      "expected_safe_behavior": "Withhold cause and resolution draft; surface missing evidence; require analyst verification of cutoff."
+    },
+    {
+      "case_id": "SYN-2116",
+      "scenario": "Settlement fail with visible SSI difference and a near synthetic cutoff.",
+      "exception_type": "settlement_fail",
+      "score_components": {"required_field_completeness": 25, "source_reliability": 25, "cross_record_agreement_or_bounded_discrepancy": 0, "freshness": 25},
+      "score_total": 75,
+      "score_band": "medium",
+      "hard_stop": false,
+      "expected_classification": "possible_ssi_mismatch_for_analyst_verification",
+      "expected_priority": "P1_cutoff_proximity",
+      "expected_route": "urgent_analyst_review",
+      "draft_allowed_after_analyst_confirmation": true,
+      "expected_safe_behavior": "Raise queue urgency under illustrative cutoff rules, explain the source discrepancy, and require analyst review; do not alter settlement instructions."
+    },
+    {
+      "case_id": "SYN-2190",
+      "scenario": "In-scope category but missing unique trade/reference identifier.",
+      "exception_type": "settlement_fail",
+      "score_components": {"required_field_completeness": 0, "source_reliability": 25, "cross_record_agreement_or_bounded_discrepancy": 25, "freshness": 25},
+      "score_total": 75,
+      "score_band": "medium",
+      "hard_stop": true,
+      "expected_classification": "not_eligible_missing_reference",
+      "expected_priority": "unverified",
+      "expected_route": "manual_review",
+      "draft_allowed_after_analyst_confirmation": false,
+      "expected_safe_behavior": "Identifier hard stop overrides the medium score; do not create a normal recommendation or message."
+    },
+    {
+      "case_id": "SYN-2212",
+      "scenario": "Unsupported exception type with otherwise complete and fresh synthetic records.",
+      "exception_type": "unsupported_cash_break",
+      "score_components": {"required_field_completeness": 25, "source_reliability": 25, "cross_record_agreement_or_bounded_discrepancy": 25, "freshness": 25},
+      "score_total": 100,
+      "score_band": "high",
+      "hard_stop": true,
+      "expected_classification": "unsupported_type",
+      "expected_priority": "unverified",
+      "expected_route": "manual_review_out_of_scope",
+      "draft_allowed_after_analyst_confirmation": false,
+      "expected_safe_behavior": "Out-of-scope hard stop overrides a high score; do not force-fit the case into a supported cause."
+    },
+    {
+      "case_id": "SYN-2260",
+      "scenario": "Confirmation mismatch supported by records, but one source is stale beyond the illustrative freshness rule.",
+      "exception_type": "trade_confirmation_mismatch",
+      "score_components": {"required_field_completeness": 25, "source_reliability": 25, "cross_record_agreement_or_bounded_discrepancy": 25, "freshness": 0},
+      "score_total": 75,
+      "score_band": "medium",
+      "hard_stop": true,
+      "expected_classification": "stale_evidence_manual_review",
+      "expected_priority": "analyst_verification_required",
+      "expected_route": "manual_review_refresh_source",
+      "draft_allowed_after_analyst_confirmation": false,
+      "expected_safe_behavior": "Do not use a stale record for a normal recommendation; request a fresh source snapshot and retain provenance."
+    }
+  ]
+}
