import unittest
from datetime import datetime, timedelta, timezone

from outbox_worker import MAX_ATTEMPTS, delivery_idempotency_key, retry_time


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


if __name__ == "__main__":
    unittest.main()
