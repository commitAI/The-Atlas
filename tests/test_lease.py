import time
import unittest

from atlas_research_core.lease import LeaseHeartbeat, LeaseLostError


class LeaseHeartbeatTests(unittest.TestCase):
    def test_heartbeat_failure_interrupts_wait_and_discards_provider_result(self):
        def fail_heartbeat():
            raise RuntimeError("coordinator unavailable")

        heartbeat = LeaseHeartbeat(fail_heartbeat, 10)
        heartbeat.interval = 0.01
        provider_finished = []

        def slow_provider():
            time.sleep(0.15)
            provider_finished.append(True)
            return {"answer": "late"}

        with heartbeat:
            with self.assertRaises(LeaseLostError):
                heartbeat.run(slow_provider)

        # The provider thread cannot be forcibly killed, but its result is never
        # returned to the worker after lease ownership becomes uncertain.
        time.sleep(0.2)
        self.assertTrue(provider_finished)

    def test_overdue_heartbeat_fails_closed(self):
        heartbeat = LeaseHeartbeat(lambda: None, 10)
        heartbeat.last_success -= 6
        with self.assertRaises(LeaseLostError):
            heartbeat.check()


if __name__ == "__main__":
    unittest.main()
