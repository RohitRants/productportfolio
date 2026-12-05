#!/usr/bin/env python3
"""Reference worker for ops_notify durable notification outbox.

SAFE DEFAULT: channel adapters are simulated only. This program does not send
email, contact counterparties, or invoke bank systems. It requires explicit
DATABASE_URL and only processes the schema in durable-outbox-schema.sql.

Delivery is at-least-once, not exactly-once. A provider may accept a request
just before a worker crashes; a later retry can therefore duplicate delivery.
"""
from __future__ import annotations

import asyncio
import logging
import os
import signal
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from psycopg import AsyncConnection
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

LOG = logging.getLogger("outbox_worker")
MAX_ATTEMPTS = 4  # initial dispatch + retries at T+1m, T+5m, T+15m
RETRY_OFFSETS_SECONDS = {1: 60, 2: 300, 3: 900}


@dataclass(frozen=True)
class Settings:
    database_url: str
    workers: int = 2
    poll_seconds: float = 1.0
    lease_seconds: int = 30
    renew_seconds: int = 10
    connect_timeout: int = 5
    simulated_fail_channels: frozenset[str] = frozenset()
    simulated_unavailable_channels: frozenset[str] = frozenset()

    @classmethod
    def from_env(cls) -> "Settings":
        url = os.getenv("DATABASE_URL", "").strip()
        if not url:
            raise RuntimeError("DATABASE_URL is required")
        workers = int(os.getenv("WORKER_COUNT", "2"))
        lease_seconds = int(os.getenv("LEASE_SECONDS", "30"))
        renew_seconds = int(os.getenv("LEASE_RENEW_SECONDS", "10"))
        if workers < 1:
            raise ValueError("WORKER_COUNT must be >= 1")
        if lease_seconds < 5 or renew_seconds < 1 or renew_seconds >= lease_seconds:
            raise ValueError("Require 1 <= LEASE_RENEW_SECONDS < LEASE_SECONDS and lease >= 5")
        return cls(
            database_url=url,
            workers=workers,
            poll_seconds=float(os.getenv("POLL_SECONDS", "1")),
            lease_seconds=lease_seconds,
            renew_seconds=renew_seconds,
            connect_timeout=int(os.getenv("DB_CONNECT_TIMEOUT", "5")),
            simulated_fail_channels=_csv_env("SIMULATE_FAIL_CHANNELS"),
            simulated_unavailable_channels=_csv_env("SIMULATE_UNAVAILABLE_CHANNELS"),
        )


def _csv_env(key: str) -> frozenset[str]:
    return frozenset(x.strip() for x in os.getenv(key, "").split(",") if x.strip())


@dataclass(frozen=True)
class Delivery:
    delivery_id: uuid.UUID
    event_id: uuid.UUID
    recipient_subject_id: str
    recipient_role: str
    channel: str
    idempotency_key: str
    attempt_no: int
    lease_token: uuid.UUID
    first_attempt_at: datetime
    case_id: uuid.UUID
    event_type: str
    exception_category: str
    priority: str
    milestone_type: str | None
    milestone_due_at: datetime | None
    cutoff_minutes_remaining: int | None
    template_key: str
    template_version: int


class DispatchError(Exception):
    def __init__(self, code: str, message: str, *, channel_unavailable: bool = False):
        super().__init__(message)
        self.code = code
        self.safe_message = message[:240]
        self.channel_unavailable = channel_unavailable


class SimulatedChannelAdapter:
    """Safe local adapter: success/failure is logged; no network delivery occurs."""

    def __init__(self, settings: Settings):
        self.settings = settings

    async def dispatch(self, delivery: Delivery) -> str:
        channel = delivery.channel
        if channel in self.settings.simulated_fail_channels:
            unavailable = channel in self.settings.simulated_unavailable_channels
            raise DispatchError(
                "simulated_channel_unavailable" if unavailable else "simulated_transient_failure",
                f"Simulated {channel} dispatch failure",
                channel_unavailable=unavailable,
            )
        LOG.info(
            "SIMULATED_DISPATCH channel=%s event_id=%s delivery_id=%s recipient_role=%s",
            channel,
            delivery.event_id,
            delivery.delivery_id,
            delivery.recipient_role,
        )
        # Simulated result only. Do not interpret it as a real provider receipt.
        return "simulated-accepted"


CLAIM_SQL = """
SELECT d.delivery_id, d.event_id, d.recipient_subject_id, d.recipient_role,
       d.channel, d.idempotency_key, d.attempt_count, d.lease_token,
       d.first_attempt_at, d.delivery_state, d.lease_until,
       e.case_id, e.event_type, e.exception_category, e.priority,
       e.milestone_type, e.milestone_due_at, e.cutoff_minutes_remaining,
       e.template_key, e.template_version, e.event_state
FROM ops_notify.notification_delivery AS d
JOIN ops_notify.notification_event AS e ON e.event_id = d.event_id
WHERE (
        (d.delivery_state IN ('pending','retry_wait')
         AND d.next_attempt_at <= clock_timestamp())
        OR
        (d.delivery_state = 'leased' AND d.lease_until <= clock_timestamp())
      )
  AND e.event_state <> 'cancelled'
ORDER BY d.next_attempt_at, d.created_at
FOR UPDATE OF d SKIP LOCKED
LIMIT 1
"""


async def refresh_event_state(conn: AsyncConnection, event_id: uuid.UUID) -> None:
    """Derive event aggregate state from its channel deliveries."""
    await conn.execute(
        """
        UPDATE ops_notify.notification_event e
        SET event_state = CASE
              WHEN NOT EXISTS (
                SELECT 1 FROM ops_notify.notification_delivery d
                WHERE d.event_id=e.event_id AND d.delivery_state <> 'cancelled'
              ) THEN 'cancelled'
              WHEN EXISTS (
                SELECT 1 FROM ops_notify.notification_delivery d
                WHERE d.event_id=e.event_id
                  AND d.delivery_state IN ('pending','leased','retry_wait')
              ) THEN 'processing'
              WHEN EXISTS (
                SELECT 1 FROM ops_notify.notification_delivery d
                WHERE d.event_id=e.event_id AND d.delivery_state='terminal_failure'
              ) AND EXISTS (
                SELECT 1 FROM ops_notify.notification_delivery d
                WHERE d.event_id=e.event_id AND d.delivery_state IN ('accepted','delivered')
              ) THEN 'partial_failure'
              WHEN EXISTS (
                SELECT 1 FROM ops_notify.notification_delivery d
                WHERE d.event_id=e.event_id AND d.delivery_state='terminal_failure'
              ) THEN 'terminal_failure'
              ELSE 'complete'
            END,
            completed_at = CASE
              WHEN NOT EXISTS (
                SELECT 1 FROM ops_notify.notification_delivery d
                WHERE d.event_id=e.event_id
                  AND d.delivery_state IN ('pending','leased','retry_wait')
              ) THEN COALESCE(e.completed_at, clock_timestamp())
              ELSE NULL
            END
        WHERE e.event_id=%s
        """,
        (event_id,),
    )


def retry_time(first_attempt_at: datetime, failed_attempt_no: int) -> datetime | None:
    """Return fixed retry deadline T+1/T+5/T+15 from original dispatch time."""
    offset = RETRY_OFFSETS_SECONDS.get(failed_attempt_no)
    if offset is None:
        return None
    return first_attempt_at + timedelta(seconds=offset)


def delivery_idempotency_key(event_id: uuid.UUID | str, recipient_subject_id: str, channel: str) -> str:
    """Stable per-event, recipient, and channel key; retry attempts reuse it."""
    return f"{event_id}:{recipient_subject_id}:{channel}"


async def _expire_lease(conn: AsyncConnection, row: dict[str, Any]) -> None:
    """Convert an abandoned in-flight attempt into a scheduled retry/terminal failure."""
    delivery_id = row["delivery_id"]
    attempt_no = row["attempt_count"]
    now = datetime.now(timezone.utc)
    due = retry_time(row["first_attempt_at"], attempt_no)
    terminal = due is None
    await conn.execute(
        """
        UPDATE ops_notify.notification_attempt
        SET outcome='transient_failure', error_code='lease_expired',
            sanitized_error_summary='Worker lease expired before result was recorded',
            attempt_finished_at=clock_timestamp()
        WHERE delivery_id=%s AND attempt_no=%s AND outcome='started'
        """,
        (delivery_id, attempt_no),
    )
    await conn.execute(
        """
        UPDATE ops_notify.notification_delivery
        SET delivery_state=%s,
            next_attempt_at=%s,
            terminal_at=CASE WHEN %s THEN clock_timestamp() ELSE NULL END,
            last_error_code='lease_expired',
            last_error_summary='Worker lease expired before result was recorded',
            lease_token=NULL, lease_until=NULL, updated_at=clock_timestamp()
        WHERE delivery_id=%s AND delivery_state='leased' AND lease_token=%s
        """,
        (
            "terminal_failure" if terminal else "retry_wait",
            now if terminal else max(now, due),
            terminal,
            delivery_id,
            row["lease_token"],
        ),
    )
    # Expired workbench deliveries trigger the same immediate, idempotent,
    # alert-only email fallback as a recorded dispatch failure.
    if row["channel"] == "workbench":
        await conn.execute(
            """
            INSERT INTO ops_notify.notification_delivery
                (event_id, recipient_subject_id, recipient_role, channel, idempotency_key)
            VALUES (%s,%s,%s,'secure_email',%s)
            ON CONFLICT (event_id, recipient_subject_id, channel) DO NOTHING
            """,
            (row["event_id"], row["recipient_subject_id"], row["recipient_role"],
             delivery_idempotency_key(row["event_id"], row["recipient_subject_id"], "secure_email")),
        )
        await conn.execute(
            """
            UPDATE ops_notify.notification_delivery
            SET next_attempt_at=LEAST(next_attempt_at, clock_timestamp()),
                updated_at=clock_timestamp()
            WHERE event_id=%s AND recipient_subject_id=%s AND channel='secure_email'
              AND delivery_state IN ('pending','retry_wait')
            """,
            (row["event_id"], row["recipient_subject_id"]),
        )
    await refresh_event_state(conn, row["event_id"])
    # If email had already exhausted retries, this could be the final channel
    # transition; persist the offline-contingency flag before committing.
    cur = await conn.execute(
        """
        SELECT
          bool_or(channel='workbench' AND delivery_state='terminal_failure') AS wb_failed,
          bool_or(channel='secure_email' AND delivery_state='terminal_failure') AS email_failed,
          bool_or(delivery_state IN ('accepted','delivered')) AS any_ok
        FROM ops_notify.notification_delivery WHERE event_id=%s
        """,
        (row["event_id"],),
    )
    states = await cur.fetchone()
    if states and states["wb_failed"] and states["email_failed"] and not states["any_ok"]:
        await conn.execute(
            """
            INSERT INTO ops_notify.offline_contingency_flag
                (event_id, case_id, milestone_id, trigger_reason)
            SELECT event_id, case_id, milestone_id, 'all_channels_failed'
            FROM ops_notify.notification_event WHERE event_id=%s
            ON CONFLICT (event_id) DO NOTHING
            """,
            (row["event_id"],),
        )
    LOG.warning("LEASE_EXPIRED delivery_id=%s attempt=%s terminal=%s", delivery_id, attempt_no, terminal)


async def claim_one(pool: AsyncConnectionPool, settings: Settings) -> Delivery | None:
    """Claim one due delivery with SKIP LOCKED and a fencing lease token."""
    async with pool.connection() as conn:
        async with conn.transaction():
            cur = await conn.execute(CLAIM_SQL)
            row = await cur.fetchone()
            if row is None:
                return None
            if row["delivery_state"] == "leased":
                await _expire_lease(conn, row)
                return None
            delivery_id = row["delivery_id"]
            attempt_no = row["attempt_count"] + 1
            lease_token = uuid.uuid4()
            cur = await conn.execute(
                """
                UPDATE ops_notify.notification_delivery
                SET delivery_state='leased', lease_token=%s,
                    lease_until=clock_timestamp() + (%s * interval '1 second'),
                    attempt_count=%s,
                    first_attempt_at=COALESCE(first_attempt_at, clock_timestamp()),
                    last_attempt_at=clock_timestamp(), updated_at=clock_timestamp()
                WHERE delivery_id=%s AND delivery_state IN ('pending','retry_wait')
                RETURNING first_attempt_at
                """,
                (lease_token, settings.lease_seconds, attempt_no, delivery_id),
            )
            updated = await cur.fetchone()
            if updated is None:
                return None
            first_attempt_at = updated["first_attempt_at"]
            await conn.execute(
                """
                INSERT INTO ops_notify.notification_attempt
                    (delivery_id, attempt_no, attempt_started_at, outcome)
                VALUES (%s,%s,clock_timestamp(),'started')
                ON CONFLICT (delivery_id, attempt_no) DO NOTHING
                """,
                (delivery_id, attempt_no),
            )
            await refresh_event_state(conn, row["event_id"])
            return Delivery(
                delivery_id=delivery_id,
                event_id=row["event_id"],
                recipient_subject_id=row["recipient_subject_id"],
                recipient_role=row["recipient_role"],
                channel=row["channel"],
                idempotency_key=row["idempotency_key"],
                attempt_no=attempt_no,
                lease_token=lease_token,
                first_attempt_at=first_attempt_at,
                case_id=row["case_id"],
                event_type=row["event_type"],
                exception_category=row["exception_category"],
                priority=row["priority"],
                milestone_type=row["milestone_type"],
                milestone_due_at=row["milestone_due_at"],
                cutoff_minutes_remaining=row["cutoff_minutes_remaining"],
                template_key=row["template_key"],
                template_version=row["template_version"],
            )


async def renew_lease(
    pool: AsyncConnectionPool,
    delivery: Delivery,
    settings: Settings,
    stop: asyncio.Event,
    lost: asyncio.Event,
) -> None:
    """Renew a lease on its own DB connection; stop if the fencing token is lost."""
    while not stop.is_set():
        try:
            await asyncio.wait_for(stop.wait(), timeout=settings.renew_seconds)
            return
        except asyncio.TimeoutError:
            pass
        try:
            async with pool.connection() as conn:
                async with conn.transaction():
                    cur = await conn.execute(
                        """
                        UPDATE ops_notify.notification_delivery
                        SET lease_until=clock_timestamp() + (%s * interval '1 second'),
                            updated_at=clock_timestamp()
                        WHERE delivery_id=%s AND delivery_state='leased' AND lease_token=%s
                        RETURNING delivery_id
                        """,
                        (settings.lease_seconds, delivery.delivery_id, delivery.lease_token),
                    )
                    if await cur.fetchone() is None:
                        lost.set()
                        LOG.error("LEASE_LOST delivery_id=%s", delivery.delivery_id)
                        return
        except Exception:
            # Brief DB hiccups are logged; next heartbeat retries. The lease is
            # considered lost only when its fencing token no longer matches.
            LOG.exception("LEASE_RENEW_ERROR delivery_id=%s", delivery.delivery_id)


async def enqueue_email_fallback(pool: AsyncConnectionPool, delivery: Delivery) -> None:
    """Create/expedite a same-event email delivery after a workbench failure."""
    async with pool.connection() as conn:
        async with conn.transaction():
            await conn.execute(
                """
                INSERT INTO ops_notify.notification_delivery
                    (event_id, recipient_subject_id, recipient_role, channel, idempotency_key)
                VALUES (%s,%s,%s,'secure_email',%s)
                ON CONFLICT (event_id, recipient_subject_id, channel) DO NOTHING
                """,
                (
                    delivery.event_id,
                    delivery.recipient_subject_id,
                    delivery.recipient_role,
                    delivery_idempotency_key(
                        delivery.event_id, delivery.recipient_subject_id, "secure_email"
                    ),
                ),
            )
            await conn.execute(
                """
                UPDATE ops_notify.notification_delivery
                SET next_attempt_at=LEAST(next_attempt_at, clock_timestamp()),
                    updated_at=clock_timestamp()
                WHERE event_id=%s AND recipient_subject_id=%s AND channel='secure_email'
                  AND delivery_state IN ('pending','retry_wait')
                """,
                (delivery.event_id, delivery.recipient_subject_id),
            )
            await refresh_event_state(conn, delivery.event_id)


async def flag_offline_contingency(
    pool: AsyncConnectionPool,
    delivery: Delivery,
    reason: str,
) -> None:
    """Durably mark manual contingency; never sends through a new channel."""
    if reason not in {"workbench_unavailable", "all_channels_failed", "outbox_database_unavailable"}:
        reason = "all_channels_failed"
    try:
        async with pool.connection() as conn:
            async with conn.transaction():
                await conn.execute(
                    """
                    INSERT INTO ops_notify.offline_contingency_flag
                        (event_id, case_id, milestone_id, trigger_reason)
                    SELECT event_id, case_id, milestone_id, %s
                    FROM ops_notify.notification_event WHERE event_id=%s
                    ON CONFLICT (event_id) DO NOTHING
                    """,
                    (reason, delivery.event_id),
                )
        LOG.critical(
            "OFFLINE_CONTINGENCY_REQUIRED case_id=%s event_id=%s reason=%s",
            delivery.case_id,
            delivery.event_id,
            reason,
        )
    except Exception:
        # If the database itself is unavailable, only the organization's
        # out-of-band service/operations incident process can handle this.
        LOG.critical(
            "OFFLINE_CONTINGENCY_DB_WRITE_FAILED case_id=%s event_id=%s reason=%s",
            delivery.case_id,
            delivery.event_id,
            reason,
            exc_info=True,
        )


async def maybe_flag_all_channels_failed(pool: AsyncConnectionPool, delivery: Delivery) -> None:
    async with pool.connection() as conn:
        cur = await conn.execute(
            """
            SELECT
              bool_or(channel='workbench' AND delivery_state='terminal_failure') AS wb_failed,
              bool_or(channel='secure_email' AND delivery_state='terminal_failure') AS email_failed,
              bool_or(channel='workbench' AND delivery_state IN ('accepted','delivered')) AS wb_ok,
              bool_or(channel='secure_email' AND delivery_state IN ('accepted','delivered')) AS email_ok
            FROM ops_notify.notification_delivery WHERE event_id=%s
            """,
            (delivery.event_id,),
        )
        row = await cur.fetchone()
    if row and row["wb_failed"] and row["email_failed"] and not row["wb_ok"] and not row["email_ok"]:
        await flag_offline_contingency(pool, delivery, "all_channels_failed")


async def record_success(pool: AsyncConnectionPool, delivery: Delivery, provider_ref: str) -> None:
    async with pool.connection() as conn:
        async with conn.transaction():
            await conn.execute(
                """
                UPDATE ops_notify.notification_attempt
                SET outcome='delivered', provider_reference=%s,
                    attempt_finished_at=clock_timestamp()
                WHERE delivery_id=%s AND attempt_no=%s AND outcome='started'
                """,
                (provider_ref[:200], delivery.delivery_id, delivery.attempt_no),
            )
            cur = await conn.execute(
                """
                UPDATE ops_notify.notification_delivery
                SET delivery_state='delivered', provider_reference=%s,
                    accepted_at=COALESCE(accepted_at, clock_timestamp()),
                    delivered_at=clock_timestamp(), terminal_at=NULL,
                    lease_token=NULL, lease_until=NULL, last_error_code=NULL,
                    last_error_summary=NULL, updated_at=clock_timestamp()
                WHERE delivery_id=%s AND delivery_state='leased' AND lease_token=%s
                RETURNING event_id
                """,
                (provider_ref[:200], delivery.delivery_id, delivery.lease_token),
            )
            row = await cur.fetchone()
            if row:
                await refresh_event_state(conn, row["event_id"])
            else:
                LOG.error("SUCCESS_AFTER_LEASE_LOST delivery_id=%s; duplicate delivery is possible", delivery.delivery_id)


async def record_failure(
    pool: AsyncConnectionPool,
    delivery: Delivery,
    error: DispatchError,
) -> None:
    due = retry_time(delivery.first_attempt_at, delivery.attempt_no)
    terminal = due is None
    if due is not None:
        due = max(due, datetime.now(timezone.utc))
    async with pool.connection() as conn:
        async with conn.transaction():
            await conn.execute(
                """
                UPDATE ops_notify.notification_attempt
                SET outcome='transient_failure', error_code=%s,
                    sanitized_error_summary=%s, attempt_finished_at=clock_timestamp()
                WHERE delivery_id=%s AND attempt_no=%s AND outcome='started'
                """,
                (error.code[:80], error.safe_message, delivery.delivery_id, delivery.attempt_no),
            )
            cur = await conn.execute(
                """
                UPDATE ops_notify.notification_delivery
                SET delivery_state=%s, next_attempt_at=%s,
                    terminal_at=CASE WHEN %s THEN clock_timestamp() ELSE NULL END,
                    last_error_code=%s, last_error_summary=%s,
                    lease_token=NULL, lease_until=NULL, updated_at=clock_timestamp()
                WHERE delivery_id=%s AND delivery_state='leased' AND lease_token=%s
                RETURNING event_id
                """,
                (
                    "terminal_failure" if terminal else "retry_wait",
                    due or datetime.now(timezone.utc),
                    terminal,
                    error.code[:80],
                    error.safe_message,
                    delivery.delivery_id,
                    delivery.lease_token,
                ),
            )
            row = await cur.fetchone()
            if row:
                await refresh_event_state(conn, row["event_id"])
            else:
                LOG.error("FAILURE_AFTER_LEASE_LOST delivery_id=%s", delivery.delivery_id)

    LOG.warning(
        "DISPATCH_FAILED channel=%s event_id=%s delivery_id=%s attempt=%s terminal=%s code=%s",
        delivery.channel,
        delivery.event_id,
        delivery.delivery_id,
        delivery.attempt_no,
        terminal,
        error.code,
    )
    if delivery.channel == "workbench":
        # Cross-channel fallback is immediate and idempotent, even for a routine
        # workbench-only reminder whose primary workbench dispatch failed.
        await enqueue_email_fallback(pool, delivery)
        if error.channel_unavailable:
            await flag_offline_contingency(pool, delivery, "workbench_unavailable")
    await maybe_flag_all_channels_failed(pool, delivery)


async def handle_delivery(
    pool: AsyncConnectionPool,
    delivery: Delivery,
    adapter: SimulatedChannelAdapter,
    settings: Settings,
) -> None:
    stop = asyncio.Event()
    lost = asyncio.Event()
    heartbeat = asyncio.create_task(renew_lease(pool, delivery, settings, stop, lost))
    try:
        result = await asyncio.wait_for(adapter.dispatch(delivery), timeout=settings.lease_seconds - 2)
        if lost.is_set():
            LOG.error("DISPATCH_FINISHED_AFTER_LEASE_LOSS delivery_id=%s", delivery.delivery_id)
        await record_success(pool, delivery, result)
    except asyncio.TimeoutError:
        await record_failure(
            pool,
            delivery,
            DispatchError("adapter_timeout", "Channel adapter exceeded worker timeout"),
        )
    except DispatchError as exc:
        await record_failure(pool, delivery, exc)
    except Exception as exc:  # avoid leaking provider details into logs/schema
        await record_failure(
            pool,
            delivery,
            DispatchError("unexpected_adapter_error", f"Adapter error: {type(exc).__name__}"),
        )
    finally:
        stop.set()
        try:
            await asyncio.wait_for(heartbeat, timeout=2)
        except asyncio.TimeoutError:
            heartbeat.cancel()
            await asyncio.gather(heartbeat, return_exceptions=True)


async def worker_loop(
    worker_id: int,
    pool: AsyncConnectionPool,
    adapter: SimulatedChannelAdapter,
    settings: Settings,
    stop: asyncio.Event,
) -> None:
    LOG.info("worker_started worker_id=%s", worker_id)
    while not stop.is_set():
        try:
            delivery = await claim_one(pool, settings)
            if delivery is None:
                try:
                    await asyncio.wait_for(stop.wait(), timeout=settings.poll_seconds)
                except asyncio.TimeoutError:
                    pass
                continue
            LOG.info(
                "delivery_claimed worker=%s delivery_id=%s event_id=%s channel=%s attempt=%s",
                worker_id,
                delivery.delivery_id,
                delivery.event_id,
                delivery.channel,
                delivery.attempt_no,
            )
            await handle_delivery(pool, delivery, adapter, settings)
        except asyncio.CancelledError:
            raise
        except Exception:
            LOG.exception("worker_loop_error worker_id=%s", worker_id)
            try:
                await asyncio.wait_for(stop.wait(), timeout=max(1.0, settings.poll_seconds))
            except asyncio.TimeoutError:
                pass
    LOG.info("worker_stopped worker_id=%s", worker_id)


async def run() -> None:
    settings = Settings.from_env()
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    LOG.warning("SIMULATED_ONLY: no real email or external message delivery is configured")
    pool = AsyncConnectionPool(
        conninfo=settings.database_url,
        min_size=1,
        max_size=max(4, settings.workers * 3),
        timeout=settings.connect_timeout,
        kwargs={"row_factory": dict_row},
        open=False,
    )
    await pool.open()
    await pool.wait()
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:
            pass
    adapter = SimulatedChannelAdapter(settings)
    tasks = [
        asyncio.create_task(worker_loop(i + 1, pool, adapter, settings, stop))
        for i in range(settings.workers)
    ]
    try:
        await asyncio.gather(*tasks)
    finally:
        stop.set()
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await pool.close()


if __name__ == "__main__":
    asyncio.run(run())
