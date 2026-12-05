# Investment-Banking Operations Agentic AI — Initial Use-Case Report

## Executive summary

The proposed case study is an **agentic AI workflow for post-trade exception triage and messaging resolution**, initially focused on **settlement fails** and **trade-confirmation mismatches**.

The product opportunity is to reduce the manual effort and time needed to investigate, prioritize, route, and coordinate resolution of operational breaks—while retaining appropriate human control over consequential actions. The system should help operations teams move from detection to verified resolution; it should not be framed as an autonomous system that changes trade records, settlement instructions, or funds without authorization.

This is a strong fit for the portfolio because it builds on the repo’s consistent themes—narrow scope, named human accountability, explicit guardrails, and measurable outcomes—while representing your stated expertise in **investment-banking operations and risk management**, rather than the current technology/vendor-risk case.

## Use-case definition

**Working title:** *Agentic AI for Post-Trade Exception Triage and Messaging Resolution*

**Users:** Post-trade operations analysts and team leads, with relevant downstream operations, risk, or control functions involved according to the exception and escalation rules.

**MVP categories:**

1. **Settlement fails**
2. **Trade-confirmation mismatches**

**Core workflow:** Detect or receive a break, assemble relevant context, classify and prioritize it, identify the likely next step, prepare or coordinate a resolution message, track responses and status, and escalate cases that remain unresolved or require human judgment.

The MVP should treat the two break categories separately in its rules and measurement. A settlement fail and a confirmation mismatch can have different causes, deadlines, owners, and closure evidence; combining them into one undifferentiated “break” metric could hide important differences.

## Candidate agent workflow

1. **Ingest and link the exception** to the relevant trade and available operational records.
2. **Classify the break** as a settlement fail or confirmation mismatch, and identify missing or conflicting information.
3. **Prioritize the case** using time-to-settlement or proximity to a relevant cutoff as a leading signal, with financial exposure and client impact as possible additional factors.
4. **Gather evidence** from permitted sources and present the supporting records, discrepancies, and rationale to the analyst.
5. **Recommend a next step**—for example, request clarification, route to a responsible team, or escalate for urgent handling.
6. **Prepare or coordinate messaging** using relevant case facts and approved templates, while tracking replies and the case’s status.
7. **Verify closure** against an authoritative operational outcome rather than treating a sent message or an analyst’s note as proof of resolution.
8. **Escalate** unresolved, ambiguous, cutoff-critical, or otherwise policy-defined cases to the responsible human owner.

This describes a proposed workflow, not a final autonomy decision. The permission to send messages, the approval boundary, and the source of verified closure remain to be confirmed.

## Candidate KPI framework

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

### Measurement principles

- Establish a **pre-launch baseline** before setting numerical targets.
- Segment results by **break category, urgency, and automation eligibility**.
- Define “resolved” using a **verified, authoritative status**, not merely a sent message or an assumed outcome.
- Treat control failures as **hard guardrail metrics**, not as trade-offs against speed or automation.
- Validate whether the available systems can reliably capture case timestamps, analyst touch time, message events, overrides, and closure status.

## Key product and risk decisions still open

1. **Message autonomy:** May the system only draft and route messages, or may it send a narrowly defined class of approved, templated messages without per-message human approval?
2. **Priority policy:** Which cutoff/time-to-settlement thresholds apply, and how should financial exposure, client impact, and other operational signals affect priority?
3. **Resolution eligibility:** Which break types and conditions qualify for straight-through handling, and which must always go to a human?
4. **Permitted actions:** What may the agent do beyond analysis and messaging? Any action that changes trade records, settlement instructions, or funds needs an explicit authorization and control model.
5. **Systems of record:** Which source provides authoritative exception status, trade details, settlement information, messaging history, and final closure evidence?
6. **Escalation ownership:** Which team or named role owns each escalation path, including urgent and unresolved cases?
7. **Baseline and KPI feasibility:** Can the existing workflow data support trustworthy measurements of handling time, resolution time, approval edits, and verified closure?

## Recommendation

Continue with this case as the investment-banking operations flagship candidate. The use case is specific enough to develop into a product narrative and prototype, and it aligns with the repository’s established approach: focus on a defined workflow, make the human/agent boundary explicit, record unresolved risks, and evaluate the product on both outcomes and guardrails.

The next decision should be the **message-sending and action-authority boundary**. That choice will shape the agent’s autonomy, approval workflow, escalation design, risk controls, and the meaning of “straight-through resolution.” After that, the next practical validation is whether authoritative closure data is available to support the KPI framework.
