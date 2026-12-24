import pytest

from eval import ask_ai, cases
from eval.cases import Case, Home
from slh.adaption import AIUnavailable
from slh.clues import Clue
from tests import small


class FakeAI:
    def __init__(self, answer):
        self.answer, self.sent = answer, []

    def ask(self, model, system, user, schema, **options):
        self.sent.append(user)
        return self.answer


def guess(place, district="Eastdist", state="Upland"):
    return {"place": place, "district": district, "state": state}


def test_the_rank_is_the_first_guess_that_is_a_hit(monkeypatch):
    monkeypatch.setattr(ask_ai.SoundModel, "load", lambda path: small.model())
    home = Home("Neelgaon", (), None, "Eastdist", "Upland", 25.10, 80.10, "exact")
    case = Case("one", "One", (Clue("a", "name", ("Nilgao",)),), home, {})
    rows = [{"id": "one", "guesses": [guess("Dunmara", "Southdist", "Lowland"), guess("Neelgaon")], "problem": None}]
    assert ask_ai.judge(rows, [case], small.places())[0]["rank"] == 2
    rows = [{"id": "one", "guesses": [guess("Dunmara", "Southdist", "Lowland")], "problem": None}]
    assert ask_ai.judge(rows, [case], small.places())[0]["rank"] is None


def test_mishearings_leave_out_every_name_in_the_published_cases():
    names = {name for group in cases.SETS for case in cases.load(group) for name in [case.home.name, *case.home.also]}
    chosen = ask_ai.names_to_mishear(ask_ai.load())
    assert len(set(chosen)) == ask_ai.MISHEARINGS and not names & set(chosen)
    assert chosen == ask_ai.names_to_mishear(ask_ai.load())


def test_only_real_mishearings_are_kept():
    ai = FakeAI({"answers": [{"name": "Tamsol", "heard": "Tamsool"}, {"name": "Birpat", "heard": "Birpat"},
                             {"name": "Unknown", "heard": "Other"}]})
    assert ask_ai.mishear(ai, ["Tamsol", "Birpat", "Dunmara"]) == [["tamsol", "tamsool"]]


def test_the_lion_case_is_never_sent_to_an_ai_model():
    ai = FakeAI({})
    with pytest.raises(SystemExit, match="never be sent"):
        ask_ai.guess_all(ai, "m", cases.load("lion"))
    assert ai.sent == [] and len(ask_ai.refuse_lion(cases.load("tuning"))) == 6


def test_a_technical_failure_is_asked_again_but_an_answer_never_is():
    chosen = cases.load("tuning")[:2]

    class Shaky(FakeAI):
        def ask(self, model, system, user, schema, **options):
            self.sent.append(user)
            if len(self.sent) == 1:
                raise AIUnavailable("network")
            return self.answer

    ai = Shaky({"guesses": [guess("Tamsol")]})
    rows = ask_ai.guess_all(ai, "m", chosen)
    assert [row["id"] for row in rows] == [case.id for case in chosen]
    assert all(row["problem"] is None for row in rows) and len(ai.sent) == 3


def test_mishearings_survive_a_fault_and_are_never_saved_half_done():
    class Shaky(FakeAI):
        def ask(self, model, system, user, schema, **options):
            self.sent.append(user)
            if "Tamsol" in user and len(self.sent) <= self.answer:
                raise AIUnavailable("http-503")
            return {"answers": [{"name": name, "heard": name + "a"} for name in user.split("\n")]}

    names = ["Birpat"] * ask_ai.BATCH + ["Tamsol"]
    assert ["tamsol", "tamsola"] in ask_ai.mishear_all(Shaky(2), names)
    with pytest.raises(SystemExit, match="run this step again"):
        ask_ai.mishear_all(Shaky(99), names)


@pytest.fixture
def choosing(monkeypatch, tmp_path):
    """`choose` with invented readings and an AI that fails in a given way for the first strong model."""
    monkeypatch.setattr(ask_ai, "RESULTS", tmp_path)
    monkeypatch.setattr(ask_ai, "AI", tmp_path / "ai.json")
    monkeypatch.setattr(ask_ai, "load", lambda: None)
    monkeypatch.setattr(ask_ai, "judge", lambda rows, chosen, places: rows)
    monkeypatch.setattr(ask_ai, "Adaption", lambda: None)
    monkeypatch.setattr(ask_ai.reader, "read_notes", lambda *_: ask_ai.reader.Reading([None] * 3, 0))

    def run(problem):
        def answer(client, model, chosen):
            bad = problem if model == ask_ai.ALONE[0] else None
            return [{"id": case.id, "guesses": [] if bad else [guess("Tamsol")], "problem": bad} for case in chosen]

        monkeypatch.setattr(ask_ai, "guess_all", answer)
        ask_ai.choose()
        return ask_ai.json.loads((tmp_path / "ai.json").read_text(encoding="utf-8"))["alone"]

    return run


def test_the_next_model_is_used_only_when_the_first_cannot_answer(choosing):
    assert choosing(None) == ask_ai.ALONE[0]
    assert choosing("bad-answer") == choosing("http-400") == ask_ai.ALONE[1]


def test_a_technical_fault_never_chooses_the_model(choosing, tmp_path):
    with pytest.raises(SystemExit, match="run this step again"):
        choosing("network")
    assert not (tmp_path / "ai.json").exists() and (tmp_path / "model_check.json").exists()


def test_a_run_that_was_cut_short_keeps_the_answers_it_already_has():
    chosen = cases.load("tuning")[:3]
    first = {"id": chosen[0].id, "guesses": [guess("Birpat")], "problem": None}
    unusable = {"id": chosen[1].id, "guesses": [], "problem": "bad-answer"}
    fault = {"id": chosen[2].id, "guesses": [], "problem": "network"}
    ai = FakeAI({"guesses": [guess("Tamsol")]})
    rows = ask_ai.guess_all(ai, "m", chosen, [first, unusable, fault])
    assert rows[:2] == [first, unusable] and rows[2]["guesses"][0]["place"] == "Tamsol" and len(ai.sent) == 1
