# PRD: Equities Post-Trade Exception Triage and Messaging Assistant

**Status:** Draft — foundation sections for review  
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

## Decisions captured so far

- Primary user: equity post-trade operations analyst.
- Secondary user: operations team lead.
- MVP entry: simulated import or manual case creation; no live production integrations.
- MVP asset class and categories: equities; settlement fails and confirmation mismatches.
- Minimum case fields: trade/reference ID, exception category, security identifier, counterparty, quantity, trade date, intended settlement date, current status, and detected/received timestamp.
- Agent authority: investigate, triage, recommend, and draft internally; human selects channel/recipient and approves every outbound message; no autonomous trade/settlement record or funds changes.
