import json

import httpx
import pytest

from slh import quota
from slh.quota import CounterDown, LimitReached, MemoryCounter, Quota, UpstashCounter


def test_the_limit_holds_for_one_day_and_then_starts_again():
    day = ["2026-12-24"]
    limited = Quota(MemoryCounter(), limit=2, day=lambda: day[0])
    assert (limited.take(), limited.take()) == (1, 0)
    with pytest.raises(LimitReached):
        limited.take()
    day[0] = "2026-12-25"
    assert limited.take() == 1


def test_the_hosted_counter_keeps_only_a_date_and_a_number():
    sent = []

    def handle(request):
        sent.append((request.url.path, request.headers["authorization"], json.loads(request.content)))
        return httpx.Response(200, json=[{"result": len(sent)}, {"result": 1}])

    counter = UpstashCounter("https://db.example/", "token", httpx.MockTransport(handle))
    limited = Quota(counter, limit=5, day=lambda: "2026-12-24")
    assert (limited.take(), limited.take()) == (4, 3)
    assert sent[0] == ("/pipeline", "Bearer token",
                       [["INCR", "ai-calls:2026-12-24"], ["EXPIRE", "ai-calls:2026-12-24", "172800"]])


@pytest.mark.parametrize("reply", [
    httpx.Response(500), httpx.Response(200, text="oops"), httpx.Response(200, json=[{"error": "x"}]),
    httpx.Response(200, json=[]), httpx.Response(200, json=[{"result": None}]),
])
def test_when_the_counter_fails_ai_calls_stop(reply):
    with pytest.raises(CounterDown):
        Quota(UpstashCounter("https://db.example", "t", httpx.MockTransport(lambda _: reply))).take()


def test_the_counter_is_chosen_from_the_environment(monkeypatch):
    for name in ("KV_REST_API_URL", "KV_REST_API_TOKEN", "UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN", "VERCEL"):
        monkeypatch.delenv(name, raising=False)
    assert quota.from_environment().limit == quota.DAILY_LIMIT
    monkeypatch.setenv("VERCEL", "1")
    assert quota.from_environment().limit == 0  # hosted without a shared counter: no AI calls
    monkeypatch.setenv("KV_REST_API_URL", "https://db.example")
    monkeypatch.setenv("KV_REST_API_TOKEN", "t")
    found = quota.from_environment()
    assert found.limit == quota.DAILY_LIMIT and isinstance(found._counter, UpstashCounter)
