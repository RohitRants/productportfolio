import uuid
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
import unittest
from datetime import datetime, timedelta, timezone

from outbox_worker import (
    MAX_ATTEMPTS,
    DispatchError,
    delivery_idempotency_key,
    record_failure,
    retry_time,
)

class RetryPolicyTests(unittest.TestCase):
    def test_retry_offsets_are_fixed_from_first_attempt(self):
        first = datetime(2026, 1, 2, 12, 0, tzinfo=timezone.utc)
        self.assertEqual(retry_time(first, 1), first + timedelta(minutes=1))
        self.assertEqual(retry_time(first, 2), first + timedelta(minutes=5))
        self.assertEqual(retry_time(first, 3), first + timedelta(minutes=15))

    def test_no_retry_after_last_allowed_attempt(self):
        first = datetime(2026, 1, 2, 12, 0, tzinfo=timezone.utc)
        self.assertEqual(MAX_ATTEMPTS, 4)
        self.assertIsNone(retry_time(first, MAX_ATTEMPTS))
        self.assertIsNone(retry_time(first, MAX_ATTEMPTS + 1))

    def test_attempt_number_zero_is_not_a_retry(self):
        first = datetime(2026, 1, 2, 12, 0, tzinfo=timezone.utc)
        self.assertIsNone(retry_time(first, 0))

    def test_delivery_key_is_stable_and_scoped_to_channel_and_recipient(self):
        event_id = "event-123"
        first = delivery_idempotency_key(event_id, "analyst-7", "workbench")
        self.assertEqual(first, delivery_idempotency_key(event_id, "analyst-7", "workbench"))
        self.assertNotEqual(first, delivery_idempotency_key(event_id, "analyst-7", "secure_email"))
        self.assertNotEqual(first, delivery_idempotency_key(event_id, "analyst-8", "workbench"))

class WorkbenchFailureRoutingTests(unittest.IsolatedAsyncioTestCase):
    async def _record_workbench_failure(self, *, channel_unavailable):
        event_id = uuid.uuid4()
        delivery = SimpleNamespace(
            delivery_id=uuid.uuid4(),
            event_id=event_id,
            recipient_subject_id="analyst-7",
            recipient_role="analyst",
            channel="workbench",
            attempt_no=1,
            lease_token=uuid.uuid4(),
            first_attempt_at=datetime.now(timezone.utc) - timedelta(minutes=2),
        )

        pool = MagicMock()
        connection_context = MagicMock()
        transaction_context = MagicMock()
        connection = MagicMock()
        cursor = MagicMock()

        connection_context.__aenter__ = AsyncMock(return_value=connection)
        connection_context.__aexit__ = AsyncMock(return_value=False)
        transaction_context.__aenter__ = AsyncMock(return_value=None)
        transaction_context.__aexit__ = AsyncMock(return_value=False)
        pool.connection.return_value = connection_context
        connection.transaction.return_value = transaction_context

        # record_failure executes the attempt update, then the delivery update.
        # The second update returns the event row used by the worker.
        cursor.fetchone = AsyncMock(return_value={"event_id": event_id})
        connection.execute = AsyncMock(side_effect=[None, cursor])

        with (
            patch("outbox_worker.refresh_event_state", new_callable=AsyncMock),
            patch("outbox_worker.enqueue_email_fallback", new_callable=AsyncMock) as fallback,
            patch("outbox_worker.flag_offline_contingency", new_callable=AsyncMock) as contingency,
            patch("outbox_worker.maybe_flag_all_channels_failed", new_callable=AsyncMock),
        ):
            await record_failure(
                pool,
                delivery,
                DispatchError(
                    "simulated_workbench_failure",
                    "Simulated workbench dispatch failure",
                    channel_unavailable=channel_unavailable,
                ),
            )

        return pool, delivery, fallback, contingency

    async def test_workbench_failure_enqueues_email_fallback(self):
        pool, delivery, fallback, contingency = await self._record_workbench_failure(
            channel_unavailable=False
        )

        fallback.assert_awaited_once_with(pool, delivery)
        contingency.assert_not_awaited()

    async def test_unavailable_workbench_also_flags_offline_contingency(self):
        pool, delivery, fallback, contingency = await self._record_workbench_failure(
            channel_unavailable=True
        )

        fallback.assert_awaited_once_with(pool, delivery)
        contingency.assert_awaited_once_with(
            pool,
            delivery,
            "workbench_unavailable",
        )

if __name__ == "__main__":
    unittest.main()
