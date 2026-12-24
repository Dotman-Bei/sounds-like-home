import json

import httpx
import pytest

from eval import ask_ai, guards, write_mishearings
from slh.adaption import AIUnavailable


def answer(request):
    names = json.loads(request.content)["messages"][1]["content"].split("\n")
    content = json.dumps({"answers": [{"name": name, "heard": name + "a"} for name in names]})
    return httpx.Response(200, json={"choices": [{"message": {"content": content}, "finish_reason": "stop"}]})


@pytest.fixture
def sent(monkeypatch, tmp_path):
    """An invented service and two invented towns. Returns every request body that was sent."""
    found = []

    def handle(request):
        found.append(json.loads(request.content))
        return answer(request)

    real = write_mishearings.Roomier
    monkeypatch.setattr(write_mishearings, "Roomier", lambda: real("test-key", httpx.MockTransport(handle)))
    monkeypatch.setattr(ask_ai, "MISHEARD", tmp_path / "misheard.json")
    monkeypatch.setattr(ask_ai, "load", lambda: None)
    monkeypatch.setattr(ask_ai, "names_to_mishear", lambda places: ["Tamsol", "Birpat"])
    monkeypatch.setattr(guards, "require_lock", lambda: {})
    return found


def test_only_the_answer_limit_differs_from_the_locked_script(sent):
    write_mishearings.main()
    old = []
    client = ask_ai.Adaption("test-key", httpx.MockTransport(lambda r: old.append(json.loads(r.content)) or answer(r)))
    ask_ai.mishear(client, ["Tamsol", "Birpat"])
    assert old[0]["max_completion_tokens"] == 4000 and sent[0]["max_completion_tokens"] == 16_000
    assert {**old[0], "max_completion_tokens": 16_000} == sent[0]


def test_mishearings_are_written_once(sent):
    write_mishearings.main()
    body = json.loads(ask_ai.MISHEARD.read_text(encoding="utf-8"))
    assert body["pairs"] == [["tamsol", "tamsola"], ["birpat", "birpata"]] and body["asked"] == 2
    with pytest.raises(SystemExit, match="already written"):
        write_mishearings.main()
    assert len(sent) == 1


def test_a_failed_batch_says_why_and_nothing_else(capsys):
    cut = httpx.Response(200, json={"choices": [{"message": {"content": None}, "finish_reason": "length"}]})
    client = write_mishearings.Roomier("test-key", httpx.MockTransport(lambda _: cut))
    with pytest.raises(AIUnavailable):
        client.ask("m", "s", "private words", ask_ai.MISHEARING_SCHEMA)
    assert capsys.readouterr().out == "one batch failed: too-long\n"


def test_nothing_is_sent_without_the_committed_lock(sent, monkeypatch):
    def refuse():
        raise guards.NotAllowed("no lock")

    monkeypatch.setattr(guards, "require_lock", refuse)
    with pytest.raises(guards.NotAllowed):
        write_mishearings.main()
    assert sent == []
