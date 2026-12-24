"""Count AI calls per day, so that a public link cannot run up the bill. Only a date and a number are kept."""

import os
import threading
from collections.abc import Callable
from datetime import UTC, datetime

import httpx

DAILY_LIMIT = 300


class LimitReached(Exception):
    """No AI calls are left today."""


class CounterDown(Exception):
    """The shared counter cannot be reached, so AI calls stop."""


def today() -> str:
    return datetime.now(UTC).date().isoformat()


class MemoryCounter:
    """For a laptop: one process, no account needed. Starts again when the server restarts."""

    def __init__(self) -> None:
        self._day, self._used, self._lock = "", 0, threading.Lock()

    def add(self, day: str) -> int:
        with self._lock:
            if day != self._day:
                self._day, self._used = day, 0
            self._used += 1
            return self._used


class UpstashCounter:
    """For the hosted app: every server process shares one number in Upstash Redis."""

    def __init__(self, url: str, token: str, transport: httpx.BaseTransport | None = None):
        self._url, self._headers, self._transport = url.rstrip("/"), {"Authorization": f"Bearer {token}"}, transport

    def _send(self, commands: list[list[str]]) -> list:
        try:
            with httpx.Client(transport=self._transport, timeout=4.0) as client:
                reply = client.post(f"{self._url}/pipeline", json=commands, headers=self._headers)
                reply.raise_for_status()
                return [item["result"] for item in reply.json()]
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            raise CounterDown from None

    def add(self, day: str) -> int:
        answers = self._send([["INCR", f"ai-calls:{day}"], ["EXPIRE", f"ai-calls:{day}", "172800"]])
        try:
            return int(answers[0])
        except (IndexError, TypeError, ValueError):  # an answer without a number is no answer
            raise CounterDown from None


class Quota:
    def __init__(self, counter: MemoryCounter | UpstashCounter, limit: int = DAILY_LIMIT,
                 day: Callable[[], str] = today):
        self._counter, self.limit, self._day = counter, limit, day

    def take(self) -> int:
        """Use one call and return how many are left. Raises LimitReached or CounterDown."""
        used = self._counter.add(self._day())
        if used > self.limit:
            raise LimitReached
        return self.limit - used


def from_environment() -> Quota:
    """Use Upstash when it is set up. On Vercel without it, AI calls stay off."""
    for prefix in ("KV_REST_API", "UPSTASH_REDIS_REST"):
        url, token = os.environ.get(f"{prefix}_URL"), os.environ.get(f"{prefix}_TOKEN")
        if url and token:
            return Quota(UpstashCounter(url, token))
    return Quota(MemoryCounter(), limit=0 if os.environ.get("VERCEL") else DAILY_LIMIT)
