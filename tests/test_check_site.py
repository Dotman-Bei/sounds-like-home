import httpx
import pytest

from tools.check_site import STATIONS, check, main

LINE = {"place": {}}


def site(**changes):
    """A stand-in for the hosted app. `changes` replaces the answer for one address."""
    answers = {
        "/api/stations": httpx.Response(200, json={"names": ["x"] * STATIONS}),
        "/api/rank": httpx.Response(200, json={"lines": [LINE] * 10}),
        "/api/health": httpx.Response(200, json={"ai": True}),
        "/api/results": httpx.Response(200, json={}),
        "/api/examples": httpx.Response(200, json=[{"text": "notes"}]),
        "/api/read-notes": httpx.Response(200, json={"clues": [1, 2]}),
        **changes,
    }
    page = httpx.Response(200, text="<!doctype html><html></html>")
    return httpx.Client(base_url="https://site.example",
                        transport=httpx.MockTransport(lambda request: answers.get(request.url.path, page)))


def test_a_working_site_passes():
    assert check(site(), pages=True, ai=True)["ai"] is True


@pytest.mark.parametrize(("path", "answer", "problem"), [
    ("/api/stations", httpx.Response(503, json={}), "stations answered 503"),
    ("/api/stations", httpx.Response(200, json={"names": ["x"]}), "number of stations"),
    ("/api/rank", httpx.Response(200, json={"lines": []}), "ten lines"),
    ("/api/health", httpx.Response(200, json={"ai": False}), "AI reading is off"),
    ("/api/results", httpx.Response(404, json={}), "results are missing"),
    ("/story", httpx.Response(200, text="The pages are not built yet."), "page /story is missing"),
])
def test_each_fault_is_named(path, answer, problem):
    with pytest.raises(SystemExit, match=problem):
        check(site(**{path: answer}), pages=True, ai=True)


def test_an_error_message_that_repeats_typed_text_is_a_fault():
    ten = httpx.Response(200, json={"lines": [LINE] * 10, "typed": "Rampoor"})
    with pytest.raises(SystemExit, match="repeats what was typed"):
        check(site(**{"/api/rank": ten}), pages=False, ai=False)


def test_a_deployment_that_was_given_up_needs_a_reason(tmp_path, monkeypatch, capsys):
    record = tmp_path / "record.json"
    monkeypatch.setattr("sys.argv", ["check_site", str(record)])
    record.write_text('{"url": null, "problem": "The bundle was over the size limit."}', encoding="utf-8")
    main()
    assert "PASS: recorded as not deployed" in capsys.readouterr().out
    record.write_text('{"url": null}', encoding="utf-8")
    with pytest.raises(SystemExit, match="write down why"):
        main()
