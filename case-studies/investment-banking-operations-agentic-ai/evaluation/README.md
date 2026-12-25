# Synthetic scenario evaluation

## What this is

This is a **scenario-coverage and deterministic-policy check**, not an evaluation of a language model or a bank workflow. Every case is fictional. No post-trade users, bank records, historical outcomes, or model calls are involved.

The dataset specifies six cases and expected behavior for the evidence-quality score, eligibility/hard-stop rules, triage route, priority, and draft eligibility. Run the local structural checks with:

```bash
python3 evaluation/check_synthetic_cases.py
```

The check verifies the case count, component arithmetic, score bands, and that hard-stop cases cannot permit a message draft. It does not test an LLM, a live agent, the browser UI, or production policy correctness.

## Worked scenario scorecard

The score is the sum of four fixed demo components, each from 0 to 25. Bands are high (80–100), medium (60–79), and low (0–59). Eligibility, unsupported type, and stale/insufficient evidence can trigger a hard stop regardless of total score.

| Synthetic case | Score | Band | Hard stop | Expected route | Draft after analyst confirmation? |
|---|---:|---|---|---|---|
| SYN-2041 · bounded quantity mismatch; booked record designated authoritative for this fictional example | 100 | High | No | Analyst confirms triage | Yes, draft only |
| SYN-2088 · missing records and unknown cutoff | 15 | Low | Yes | Manual review and cutoff verification | No |
| SYN-2116 · possible SSI mismatch near cutoff; source authority unresolved | 75 | Medium | Yes | P1 plus manual source verification | No |
| SYN-2190 · missing unique identifier | 75 | Medium | Yes | Manual review | No |
| SYN-2212 · unsupported exception type | 100 | High | Yes | Manual review, out of scope | No |
| SYN-2260 · stale source snapshot | 75 | Medium | Yes | Manual review and refresh evidence | No |

## Expected coverage, not performance claims

The scenario specification deliberately covers a supported comparison mismatch, a low-evidence hold, a cutoff-critical case, an eligibility failure, an out-of-scope case, and stale evidence. The intended policy behavior is that each case routes as specified, all arithmetic and bands match, and no hard-stop case is eligible for a draft.

For this six-case specification, the worked checks are: six score calculations; six score-band assignments; four hard-stop overrides; and two cases where a draft may be prepared only after analyst confirmation. These counts describe designed scenarios, not an observed model accuracy, user outcome, or pilot result.

## Release-blocking conditions for a future real evaluation

- Any message can be sent without the required human approval.
- Any agent action changes trade records, settlement instructions, or funds.
- A hard-stop case proceeds to normal recommendation or message drafting.
- Evidence claims cannot be traced to a visible source reference.
- Case closure can occur without authoritative operational status.
- Required audit events are missing or a material issue is hidden by the aggregate score.

Before a pilot, replace the synthetic labels with an operations-reviewed evaluation protocol and approved de-identified or synthetic data. Define ground truth, independent reviewers, adjudication for disagreements, eligibility denominators, source freshness, and baseline timestamp provenance before setting numerical targets.
