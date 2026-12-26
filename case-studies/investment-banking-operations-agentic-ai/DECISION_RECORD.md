# Product decision record: post-trade exception triage

**Decision:** Explore a bounded AI-assisted workflow for equity settlement fails and trade-confirmation mismatches. This is a product hypothesis, not validated user research.

## User and problem

The initial user is an equity post-trade operations analyst. The hypothesis is that assembling evidence, comparing records, prioritizing breaks near cutoffs, and coordinating follow-up may create avoidable effort. I have not interviewed operations users or measured these workflows. No productivity, risk-reduction, or financial-impact claim is made.

## Chosen MVP

Use synthetic equities cases to demonstrate intake, deterministic eligibility and field comparisons, evidence provenance, cutoff-based urgency, an evidence-quality heuristic, analyst review, simulated message approval, and closure only after an authoritative status event.

The proposed model role is limited to summarizing visible evidence, explaining a supported cause, and drafting text grounded in supplied facts. Rules handle required fields, comparisons, score arithmetic, calendar calculations, and hard stops. The demo does not call a model or connect to bank systems.

## What I chose not to build

- No real trade, settlement, identity, workbench, or secure enterprise email integration.
- No autonomous change to trade records, settlement instructions, or funds.
- No automatic selection of recipients, external message dispatch, or case closure.
- No automated resolution for unsupported, stale, materially conflicting, or out-of-scope cases.

## Trade-offs

| Choice | Cost accepted | Why now | Evidence that would change it |
|---|---|---|---|
| Two equities break types first | Excludes other products and exceptions | Keeps evidence and comparison behavior reviewable | Discovery shows one category dominates or available data cannot support both |
| Analyst confirms triage and each message | Adds human steps | Preserves accountability while value and error modes are unmeasured | Operations-reviewed evaluation and control approval support a narrow, reversible automation |
| Cutoff proximity leads urgency | Other risk signals may be missed | Cutoffs provide a concrete first policy to test | Historical review shows another validated signal better predicts harmful delay |
| Keep a four-part evidence score | Aggregate can imply false precision | Components and hard stops remain visible and independently actionable | Analysts find it adds no value beyond evidence gaps and reason codes |

## Measures and guardrails

The proposed primary outcome is median time from detected/received time to authoritative verified closure, reported by exception type and urgency. Supporting measures are analyst active handling time and the straight-through processing (STP) rate under the PRD definition. STP includes the required analyst triage confirmation and per-message approval; it does not mean “no human touch.” Establish a comparable baseline and validate timestamps before setting targets.

Hard release guards are zero unauthorized outbound messages, zero agent-initiated operational changes, and complete audit records. A faster workflow is not successful if a control guard fails.

## Next decision

Validate the workflow with analysts, team leads, and control partners. Establish source authority, data freshness, staffed calendars, cutoff handling, and authoritative closure evidence. Then decide whether the evidence-assembly and drafting steps solve a real user problem and merit a controlled pilot.
