import json

import httpx
import pytest

from slh import adaption
from slh.adaption import Adaption, AIUnavailable

SCHEMA = {"type": "object", "properties": {"n": {"type": "integer"}}, "required": ["n"], "additionalProperties": False}


def reply(content, finish="stop"):
    return httpx.Response(200, json={"choices": [{"message": {"content": content}, "finish_reason": finish}]})


def client(*replies, tries=3):
    """A client that gets these replies in order, and the list of requests it made."""
    sent, waiting = [], list(replies)

    def handle(request):
        sent.append(request)
        found = waiting.pop(0)
        if isinstance(found, Exception):
            raise found
        return found

    return Adaption("test-key", httpx.MockTransport(handle), tries), sent


@pytest.fixture(autouse=True)
def waits(monkeypatch):
    found = []
    monkeypatch.setattr(adaption.time, "sleep", found.append)
    return found


def test_the_request_asks_for_strict_json_and_no_storage():
    ai, sent = client(reply('{"n": 4}'))
    assert ai.ask("some-model", "rules", "text", SCHEMA, effort="high") == {"n": 4}
    body = json.loads(sent[0].content)
    assert body["store"] is False and body["temperature"] == 0 and body["reasoning_effort"] == "high"
    assert body["response_format"]["json_schema"]["strict"] is True
    assert sent[0].headers["authorization"] == "Bearer test-key"


def test_it_waits_and_tries_again_when_the_service_is_busy(waits):
    ai, sent = client(httpx.Response(429, headers={"retry-after": "7"}), httpx.ConnectError("down"), reply('{"n": 1}'))
    assert ai.ask("m", "s", "u", SCHEMA) == {"n": 1}
    assert len(sent) == 3 and waits == [7.0, 2.0]


def test_all_tries_share_one_time_limit(waits):
    ai, sent = client(httpx.Response(503), reply('{"n": 1}'))
    with pytest.raises(AIUnavailable, match="http-503"):
        ai.ask("m", "s", "u", SCHEMA, timeout=1.5)  # no time left to wait and ask again
    assert len(sent) == 1 and waits == []
    assert sent[0].extensions["timeout"]["read"] <= 1.5


@pytest.mark.parametrize(("replies", "reason"), [
    ([httpx.Response(401)], "http-401"),
    ([httpx.Response(503)] * 3, "http-503"),
    ([httpx.ConnectError("secret text")] * 3, "network"),
    ([reply("not json")], "bad-answer"),
    ([reply('{"other": 1}')], "bad-answer"),
    ([reply("[1]")], "bad-answer"),
    ([httpx.Response(200, json={"choices": [None]})], "bad-answer"),
    ([reply('{"n": 1', "length")], "too-long"),
])
def test_every_failure_has_a_short_reason_that_holds_no_text(replies, reason):
    ai, _ = client(*replies)
    with pytest.raises(AIUnavailable) as caught:
        ai.ask("m", "s", "private words", SCHEMA)
    assert caught.value.reason == str(caught.value) == reason


def test_without_a_key_nothing_is_sent():
    ai = Adaption("", httpx.MockTransport(lambda _: pytest.fail("a request was sent")))
    assert not ai.ready
    with pytest.raises(AIUnavailable, match="no-key"):
        ai.ask("m", "s", "u", SCHEMA)
