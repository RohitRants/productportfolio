# Agentic AI for investment-banking post-trade operations

**Interview case study · Synthetic browser walkthrough and reference artifacts · Not a production system**

## The product hypothesis

Equity post-trade operations analysts may spend avoidable time assembling evidence across records, comparing confirmations, prioritizing breaks near cutoffs, and coordinating follow-up. This is a **hypothesis**, not validated user research. I have not interviewed post-trade operations users or measured their workflow, and I make no claim about current handling time, break volumes, losses, or potential savings.

The case study explores whether a bounded AI-assisted workflow can make evidence and next steps easier to review for two initial exception types: equity settlement fails and trade-confirmation mismatches.

## The solution in one minute

This case study explores a bounded workflow for two equity post-trade exception types: settlement fails and trade-confirmation mismatches. It brings case fields and evidence references together, applies deterministic eligibility and comparison checks, and helps an analyst review the proposed priority and next step.

The control boundary is deliberate: the analyst confirms or holds triage; a message remains a draft until the analyst approves it; approval is simulated and does not send; and a case closes only after an authoritative status event. The system does not change trades, settlement instructions, or funds.

The browser walkthrough uses synthetic cases, fixed text, and deterministic demo rules. AI summarization, classification, and drafting are proposed capabilities—not implemented model behavior. This is a product hypothesis and prototype, not evidence of validated user need or production performance.

## Try the synthetic walkthrough

Open the [synthetic browser walkthrough](./demo/demo.md) to explore three fictional cases: a supported confirmation mismatch, a low-evidence settlement fail held for manual review, and a settlement fail near an illustrative cutoff. The [walkthrough source](./demo/index.html) shows the fixed evidence references, deterministic score and gates, analyst review, draft-approval simulation, and synthetic authoritative-closure event.

To run it locally, download `demo/index.html` and open it in a browser, or serve this directory with a local static server:

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000/demo/` from the repository root. The demo is self-contained and uses no external libraries. It makes no model/API calls, sends no message, and does not connect to bank systems. Its interpretation and message copy are illustrative fixed text; score, priority, gates, and workflow states use deterministic demo rules.

## What the walkthrough is designed to show

- Deterministic rules validate the in-scope case, compare supplied fields, compute the illustrative score, and apply the configured priority and hard-stop behavior.
- AI is proposed only for summarizing visible evidence, explaining a supported cause, and drafting text from supplied facts. The demo does not implement an LLM or agent orchestrator.
- Analysts can confirm or hold triage. A draft remains a preview until simulated analyst approval. Approval does not send it.
- A recommendation, note, or message does not close a case. Closure in the walkthrough requires an explicit synthetic authoritative-status event.
- The agent has no authority to change trade records, settlement instructions, or funds.

Read [product decisions and validation plan](./PRODUCT_DECISIONS.md) for the problem hypothesis, bounded-agent rationale, trade-offs, discovery questions, and assumptions that could change the design.

## How success would be evaluated

The proposed primary outcome is median time from detected/received time to authoritative verified closure, measured separately by exception type and urgency. Supporting outcomes are analyst active handling time and the straight-through processing (STP) rate, as defined in the PRD. STP here allows for the required analyst triage confirmation and per-message approval; it does not mean “no human touch.” Baselines and targets are not supplied because workflow data and timestamp provenance have not been validated.

The [synthetic evaluation set and worked scorecard](./evaluation/README.md) cover six fictional scenarios. They test score arithmetic, illustrative bands, out-of-scope and missing-evidence holds, and draft eligibility under hard-stop rules. They are not model results, user outcomes, or pilot evidence. The local scenario checker is `evaluation/check_synthetic_cases.py`.

## My product decisions and trade-offs

- **Start narrow:** I chose equity settlement fails and trade-confirmation mismatches so the evidence, comparisons, and human-review boundary are concrete. This excludes other products and break types until user discovery supports expanding the scope.
- **Keep operational authority with the analyst:** I require analyst triage confirmation and per-message approval, and I exclude autonomous changes to trades, settlement instructions, or funds. This adds human steps, but avoids treating an unvalidated prototype as an operational decision-maker.
- **Let cutoff proximity lead urgency:** I use cutoff proximity as the first urgency signal, with validated impact signals able to raise urgency. The evidence score is a transparent heuristic; hard stops override it. The thresholds and weighting remain illustrative and need operations review.

These are product-design choices, not claims about a deployed workflow. The walkthrough implements deterministic rules and simulated approval/closure interactions only; the proposed AI layer and operational integrations are not implemented. See [product decisions and validation plan](./PRODUCT_DECISIONS.md) for the detailed trade-offs, assumptions, and discovery questions.

## Technical deep dive

The PRD covers target users, intake, eligibility, triage, scoring, approvals, measurement, illustrative urgency bands, and escalation policy. The notification outbox is a separate reference subsystem, not the end-to-end case-triage agent.

- [Full PRD](./PRD/PRD_%20Equities%20Post-Trade%20Exception%20Triage%20and%20Messaging%20Assistant.md)
- [End-to-end workflow diagram](./PRD/post-trade-agent-architecture-workflow.png) ([Mermaid source](./PRD/post-trade-agent-architecture-workflow.mmd))
- [SLA escalation sequence](./PRD/sla-breach-escalation-sequence.png) ([Mermaid source](./PRD/sla-breach-escalation-sequence.mmd))
- [Durable notification outbox design](./PRD/Durable%20Notification%20Outbox%20%E2%80%94%20Technical%20Architecture.md) and [diagram](./PRD/durable-outbox-architecture.png) ([Mermaid source](./PRD/durable-outbox-architecture.mmd))
- [PostgreSQL reference schema](./PRD/durable-outbox-schema.sql)
- [Simulated outbox worker](./PRD/outbox_worker.py), [worker guide](./PRD/Durable%20outbox%20worker%20%28simulated%20MVP%29.md), [dependencies](./PRD/requirements.txt), and [retry/idempotency tests](./PRD/test_retry_policy.py)
- [One-page product decision record](./DECISION_RECORD.md)
- [Acceptance criteria and failure scenarios](./PRD/acceptance-criteria.md)

The outbox worker demonstrates simulated notification dispatch, leases, retry timing, attempt logging, and failure paths. It has no real secure enterprise email or workbench adapter. The unit tests cover retry deadlines and delivery-key behavior, plus two mocked routing checks: a workbench failure invokes secure enterprise email fallback, and an unavailable workbench also triggers the offline-contingency path. From the `PRD/` directory, `python -m unittest -v test_retry_policy` passed all six tests during this review; `python -m py_compile outbox_worker.py` also succeeded. These tests do not verify PostgreSQL persistence, multi-worker concurrency, lease recovery, or provider ambiguity; no PostgreSQL integration test has been run.

## What I would validate next

1. Whether evidence assembly and comparison are costly or error-prone enough to warrant a new workflow.
2. Which source is authoritative for each field, how source freshness is judged, and which causes can be supported from available records.
3. Whether cutoff proximity is a suitable leading urgency signal and how local market and staffed-operations calendars affect the policy.
4. Whether analysts find the evidence-quality score useful or prefer the component checks without an aggregate.
5. Which system supplies authoritative closure and reliable timestamps for a comparable baseline.
6. Whether message drafting improves work beyond existing templates, without creating unacceptable edit or routing risk.

Before an operational pilot, operations, risk/control, technology, data-governance, and model-risk partners would need to validate evidence sources, calendars, thresholds, escalation ownership, integration permissions, audit/retention, resilience, and runbooks. No production integration or outcome claim is made here.
