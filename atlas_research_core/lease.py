"""Lease supervision shared by local and remote experiment workers."""
from __future__ import annotations

import queue
import threading
import time
from typing import Callable


class LeaseLostError(RuntimeError):
    """Raised when a worker can no longer prove that it owns its experiment."""


class LeaseHeartbeat:
    """Renew a lease in the background and fail closed when renewal is uncertain.

    Provider calls run on a daemon thread so the worker can stop waiting as soon
    as lease ownership is lost. Python cannot forcibly cancel an in-flight
    provider/network call; its eventual result is discarded.
    """

    def __init__(self, heartbeat: Callable[[], object], lease_seconds: int,
                 *, label: str = "experiment"):
        self.heartbeat = heartbeat
        self.lease_seconds = lease_seconds
        self.label = label
        self.interval = max(1.0, min(lease_seconds / 3.0, 30.0))
        self.stop_event = threading.Event()
        self.failure: BaseException | None = None
        self.last_success = time.monotonic()
        self.thread = threading.Thread(target=self._renew, daemon=True)

    def _renew(self) -> None:
        while not self.stop_event.wait(self.interval):
            try:
                self.heartbeat()
                self.last_success = time.monotonic()
            except BaseException as exc:
                self.failure = exc
                self.stop_event.set()
                return

    def check(self) -> None:
        if self.failure is not None:
            raise LeaseLostError(
                f"{self.label} lease renewal failed; refusing further work"
            ) from self.failure
        # A stalled heartbeat request is also loss of certainty. Fail closed
        # before the coordinator's lease can plausibly expire.
        if time.monotonic() - self.last_success >= self.lease_seconds / 2.0:
            raise LeaseLostError(
                f"{self.label} lease renewal is overdue; refusing further work"
            )

    def run(self, operation: Callable[[], object]):
        """Run a potentially long operation while remaining responsive to lease loss."""
        result: queue.Queue = queue.Queue(maxsize=1)

        def invoke():
            try:
                result.put((True, operation()))
            except BaseException as exc:
                result.put((False, exc))

        thread = threading.Thread(target=invoke, daemon=True)
        thread.start()
        while True:
            self.check()
            try:
                ok, value = result.get(timeout=0.2)
            except queue.Empty:
                continue
            self.check()
            if ok:
                return value
            raise value

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop_event.set()
        self.thread.join(timeout=min(2.0, self.interval + 0.1))
