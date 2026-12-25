# Durable outbox worker (simulated MVP)

This reference worker polls the PostgreSQL outbox in `durable-outbox-schema.sql`. It is deliberately **simulated-only**: it does not send email or workbench messages and does not call bank, trade, settlement, or counterparty systems. It demonstrates the lease, retry, fencing, attempt-audit, fallback, and manual-contingency patterns for the interview use case.

## Requirements

- Python 3.10+
- PostgreSQL with the schema installed
- A database role with the schema's required `SELECT`, `INSERT`, and `UPDATE` permissions

From this directory:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
psql "$DATABASE_URL" -f durable-outbox-schema.sql
export DATABASE_URL='postgresql://user:password@localhost:5432/dbname'
python outbox_worker.py
```

Apply the schema before starting the worker. The worker does not create business events or delivery rows; the case/SLA transaction that owns those state changes must insert the event and recipient/channel delivery rows atomically. Do not put email addresses, rendered message bodies, trade quantities, or raw evidence in these notification tables.

## Behavior demonstrated

- Multiple workers claim due rows using `FOR UPDATE SKIP LOCKED`; a random lease token fences stale workers. The default lease is 30 seconds and renews every 10 seconds.
- Each delivery gets one initial attempt and retries at T+1, T+5, and T+15 minutes relative to its first attempt. Expired leases are recovered into that same schedule; after the final attempt they become terminal failures.
- A workbench failure creates or expedites an idempotent secure enterprise email delivery for the same event and recipient. The secure enterprise email is an alert-only fallback, not acknowledgement. A reported workbench-unavailable error durably flags offline contingency; exhaustion of both channels also flags it. An expired lease triggers secure enterprise email fallback, but is not by itself treated as proof that the workbench channel is unavailable..
- Offline-contingency flags are durable operational markers only. They do not stop or reset SLA clocks, and notification delivery does not constitute human acknowledgement.
- Attempt history is retained. Delivery is at-least-once: a provider acceptance followed by a worker crash can cause a duplicate on retry. The demo does not claim exactly-once delivery.

## Safe failure simulation

By default, simulated dispatches succeed and only log metadata. To test dispatch-failure handling, restart the worker with one or both of these comma-separated channel lists:

```bash
SIMULATE_FAIL_CHANNELS=workbench,secure_email
SIMULATE_UNAVAILABLE_CHANNELS=workbench
```

`SIMULATE_UNAVAILABLE_CHANNELS` marks those simulated failures as channel-unavailable; it must be a subset of `SIMULATE_FAIL_CHANNELS` to have an effect. Failures remain simulated; no network request is made. Avoid running a failure simulation against shared or production data.

Optional settings: `WORKER_COUNT` (default 2), `POLL_SECONDS` (1), `LEASE_SECONDS` (30), `LEASE_RENEW_SECONDS` (10), `DB_CONNECT_TIMEOUT` (5), and `LOG_LEVEL` (INFO). Require a positive worker count and a renewal interval shorter than the lease.

## Checks

```bash
python -m unittest -v test_retry_policy
python -m py_compile outbox_worker.py
```

The tests cover retry deadlines and confirm that retry timing is fixed relative to the original attempt, not progressively delayed. A real PostgreSQL integration test was not run as part of this artifact; apply the schema to a disposable database and test crash recovery, concurrency, event cancellation, and provider ambiguity before any production use.

## Production hardening still required

Replace the simulated adapter only behind bank-approved identity resolution, channel allowlists, template rendering, secure-link generation, provider idempotency where available, and secrets management. Add role-based authorization, database constraints/permissions, observability and alert routing, retention controls, cancellation/milestone checks, operational runbooks, resilience tests, and a reconciliation process for ambiguous provider outcomes. Keep human approval, recipient selection, and channel selection in the upstream workflow; this dispatcher is not an approval engine.
