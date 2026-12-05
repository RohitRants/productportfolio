-- Durable notification outbox reference schema for PostgreSQL.
-- Production-oriented design; adapt to bank-approved case, identity, and retention models.
-- No raw trade evidence, counterparty names, quantities, or email addresses are stored here.

CREATE SCHEMA IF NOT EXISTS ops_notify;

-- Canonical SLA milestone state used by the case/SLA workflow.
-- This row and its resulting notification_event/delivery rows are written in one transaction.
CREATE TABLE IF NOT EXISTS ops_notify.sla_milestone (
    milestone_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id               uuid NOT NULL,
    milestone_type        text NOT NULL CHECK (milestone_type IN (
                              'analyst_ack', 'analyst_review_start',
                              'team_lead_ack', 'duty_manager_ack'
                          )),
    cycle_no              integer NOT NULL DEFAULT 1 CHECK (cycle_no > 0),
    assigned_subject_id   text,
    current_priority      text NOT NULL CHECK (current_priority IN ('P1','P2','P3','P4')),
    due_at                timestamptz NOT NULL,
    status                text NOT NULL DEFAULT 'open' CHECK (status IN (
                              'open', 'acknowledged', 'completed', 'breached', 'cancelled'
                          )),
    escalation_stage      text NOT NULL DEFAULT 'analyst' CHECK (escalation_stage IN (
                              'analyst', 'team_lead', 'duty_manager', 'offline_contingency'
                          )),
    acknowledged_at       timestamptz,
    completed_at          timestamptz,
    breached_at           timestamptz,
    version               integer NOT NULL DEFAULT 1 CHECK (version > 0),
    created_at            timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at            timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (case_id, milestone_type, cycle_no),
    CHECK (acknowledged_at IS NULL OR status IN ('acknowledged','completed','breached')),
    CHECK (completed_at IS NULL OR status = 'completed')
);

CREATE INDEX IF NOT EXISTS ix_sla_milestone_due_open
    ON ops_notify.sla_milestone (due_at, current_priority)
    WHERE status = 'open';

CREATE INDEX IF NOT EXISTS ix_sla_milestone_case
    ON ops_notify.sla_milestone (case_id, created_at DESC);

-- Append-only audit trail for SLA transitions, timer changes, and handoffs.
-- reason_code is a controlled code, not free-form trade/counterparty text.
CREATE TABLE IF NOT EXISTS ops_notify.sla_milestone_event (
    milestone_event_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    milestone_id          uuid NOT NULL REFERENCES ops_notify.sla_milestone(milestone_id),
    case_id               uuid NOT NULL,
    event_type            text NOT NULL CHECK (event_type IN (
                              'created', 'acknowledged', 'review_started', 'breached',
                              'deadline_changed', 'priority_raised', 'priority_downgrade_confirmed',
                              'escalated', 'handed_off', 'completed', 'cancelled',
                              'offline_contingency_started'
                          )),
    from_priority         text CHECK (from_priority IS NULL OR from_priority IN ('P1','P2','P3','P4')),
    to_priority           text CHECK (to_priority IS NULL OR to_priority IN ('P1','P2','P3','P4')),
    prior_due_at          timestamptz,
    new_due_at            timestamptz,
    actor_subject_id      text,
    reason_code           text,
    occurred_at           timestamptz NOT NULL,
    recorded_at           timestamptz NOT NULL DEFAULT clock_timestamp(),
    correlation_id        uuid NOT NULL DEFAULT gen_random_uuid()
);

CREATE INDEX IF NOT EXISTS ix_sla_event_case_time
    ON ops_notify.sla_milestone_event (case_id, occurred_at DESC);

CREATE INDEX IF NOT EXISTS ix_sla_event_milestone_time
    ON ops_notify.sla_milestone_event (milestone_id, occurred_at DESC);

-- One row per logical notification event. business_event_key is generated at
-- the state-transition boundary and prevents duplicate logical events.
-- Metadata is typed/allowlisted; the email body and raw trade data are not stored.
CREATE TABLE IF NOT EXISTS ops_notify.notification_event (
    event_id                    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    business_event_key          text NOT NULL UNIQUE,
    source_milestone_event_id   uuid REFERENCES ops_notify.sla_milestone_event(milestone_event_id),
    case_id                     uuid NOT NULL,
    milestone_id                uuid REFERENCES ops_notify.sla_milestone(milestone_id),
    event_type                  text NOT NULL CHECK (event_type IN (
                                    'case_assigned', 'priority_raised', 'ack_half_time',
                                    'review_half_time', 'analyst_ack_breached',
                                    'analyst_review_breached', 'team_lead_half_time',
                                    'team_lead_ack_breached', 'duty_manager_half_time',
                                    'duty_manager_ack_breached', 'offline_contingency_required',
                                    'delivery_failure'
                                )),
    exception_category         text NOT NULL CHECK (exception_category IN (
                                    'settlement_fail', 'confirmation_mismatch'
                                )),
    priority                   text NOT NULL CHECK (priority IN ('P1','P2','P3','P4')),
    milestone_type             text,
    milestone_due_at           timestamptz,
    cutoff_minutes_remaining   integer,
    template_key               text NOT NULL,
    template_version           integer NOT NULL CHECK (template_version > 0),
    event_occurrence           integer NOT NULL DEFAULT 1 CHECK (event_occurrence > 0),
    event_state                text NOT NULL DEFAULT 'pending' CHECK (event_state IN (
                                    'pending', 'processing', 'complete', 'partial_failure',
                                    'terminal_failure', 'cancelled'
                                )),
    occurred_at                timestamptz NOT NULL,
    created_at                 timestamptz NOT NULL DEFAULT clock_timestamp(),
    completed_at               timestamptz,
    cancelled_at               timestamptz,
    cancel_reason_code         text,
    correlation_id             uuid NOT NULL DEFAULT gen_random_uuid()
);

CREATE INDEX IF NOT EXISTS ix_notification_event_case_time
    ON ops_notify.notification_event (case_id, created_at DESC);

CREATE INDEX IF NOT EXISTS ix_notification_event_pending
    ON ops_notify.notification_event (created_at)
    WHERE event_state IN ('pending','processing','partial_failure');

-- One delivery row per logical event, recipient subject, and channel.
-- Address resolution is performed by an approved identity directory at dispatch time.
CREATE TABLE IF NOT EXISTS ops_notify.notification_delivery (
    delivery_id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id                uuid NOT NULL REFERENCES ops_notify.notification_event(event_id),
    recipient_subject_id    text NOT NULL,
    recipient_role          text NOT NULL CHECK (recipient_role IN (
                                'assigned_analyst', 'operations_team_lead',
                                'operations_duty_manager'
                            )),
    channel                 text NOT NULL CHECK (channel IN ('workbench','secure_email')),
    idempotency_key         text NOT NULL UNIQUE,
    delivery_state          text NOT NULL DEFAULT 'pending' CHECK (delivery_state IN (
                                'pending', 'leased', 'retry_wait', 'accepted',
                                'delivered', 'terminal_failure', 'cancelled'
                            )),
    attempt_count           smallint NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
    next_attempt_at         timestamptz NOT NULL DEFAULT clock_timestamp(),
    lease_token             uuid,
    lease_until             timestamptz,
    provider_reference      text,
    last_error_code         text,
    last_error_summary      text,
    first_attempt_at        timestamptz,
    last_attempt_at         timestamptz,
    accepted_at             timestamptz,
    delivered_at            timestamptz,
    terminal_at             timestamptz,
    cancelled_at            timestamptz,
    cancel_reason_code      text,
    created_at              timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at              timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (event_id, recipient_subject_id, channel),
    CHECK ((delivery_state = 'leased' AND lease_token IS NOT NULL AND lease_until IS NOT NULL)
        OR (delivery_state <> 'leased'))
);

CREATE INDEX IF NOT EXISTS ix_delivery_due
    ON ops_notify.notification_delivery (next_attempt_at, created_at)
    WHERE delivery_state IN ('pending','retry_wait');

CREATE INDEX IF NOT EXISTS ix_delivery_expired_lease
    ON ops_notify.notification_delivery (lease_until)
    WHERE delivery_state = 'leased';

CREATE INDEX IF NOT EXISTS ix_delivery_event
    ON ops_notify.notification_delivery (event_id, created_at);

CREATE INDEX IF NOT EXISTS ix_delivery_terminal_failure
    ON ops_notify.notification_delivery (last_attempt_at DESC)
    WHERE delivery_state = 'terminal_failure';

-- Append-only record for each channel attempt. Never store rendered message bodies here.
CREATE TABLE IF NOT EXISTS ops_notify.notification_attempt (
    attempt_id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    delivery_id             uuid NOT NULL REFERENCES ops_notify.notification_delivery(delivery_id),
    attempt_no              smallint NOT NULL CHECK (attempt_no > 0),
    attempt_started_at      timestamptz NOT NULL,
    attempt_finished_at     timestamptz,
    outcome                 text NOT NULL CHECK (outcome IN (
                                'started', 'accepted', 'delivered', 'transient_failure',
                                'permanent_failure', 'cancelled'
                            )),
    error_code              text,
    sanitized_error_summary text,
    provider_reference      text,
    provider_status_code    integer,
    latency_ms              integer CHECK (latency_ms IS NULL OR latency_ms >= 0),
    created_at              timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (delivery_id, attempt_no)
);

CREATE INDEX IF NOT EXISTS ix_attempt_delivery_time
    ON ops_notify.notification_attempt (delivery_id, attempt_started_at DESC);

-- Suggested idempotency key construction (application-generated):
--   event business key:
--     {case_id}:{milestone_id}:{event_type}:{escalation_stage}:{event_occurrence}
--   delivery key:
--     {event_id}:{recipient_subject_id}:{channel}
-- Retry schedule: initial attempt, then retry at T+1m, T+5m, and T+15m.
-- Outbox delivery is at-least-once. Exactly-once email is not promised.

-- Transaction outline for a breach event (pseudocode comments):
-- BEGIN;
--   SELECT ... FROM ops_notify.sla_milestone WHERE milestone_id = ... FOR UPDATE;
--   UPDATE ops_notify.sla_milestone SET status='breached', breached_at=..., version=version+1 ...;
--   INSERT INTO ops_notify.sla_milestone_event (... event_type='breached' ...);
--   INSERT INTO ops_notify.notification_event (... business_event_key=...);
--   INSERT INTO ops_notify.notification_delivery (... recipient/channel rows ...)
--     ON CONFLICT (event_id, recipient_subject_id, channel) DO NOTHING;
-- COMMIT;
-- The worker dispatches only after commit.

-- Dispatcher claim outline (execute in a short transaction):
-- WITH due AS (
--   SELECT delivery_id
--   FROM ops_notify.notification_delivery
--   WHERE delivery_state IN ('pending','retry_wait')
--     AND next_attempt_at <= clock_timestamp()
--   ORDER BY next_attempt_at, created_at
--   FOR UPDATE SKIP LOCKED
--   LIMIT 100
-- )
-- UPDATE ops_notify.notification_delivery d
-- SET delivery_state='leased', lease_token=gen_random_uuid(),
--     lease_until=clock_timestamp() + interval '30 seconds',
--     attempt_count=attempt_count+1,
--     first_attempt_at=COALESCE(first_attempt_at, clock_timestamp()),
--     last_attempt_at=clock_timestamp(), updated_at=clock_timestamp()
-- FROM due WHERE d.delivery_id=due.delivery_id
-- RETURNING d.*;
