import json
from pathlib import Path

import pytest

from slh import reader
from slh.adaption import AIUnavailable
from slh.reader import MAX_CLUES, MAX_NOTES, check, read_notes

NOTES = "He calls his village  “Tamsole”.\nIt took 9 hours by train from Kolvihar. उसका घर नदी के पास है।"


def item(kind="name", names=("Tamsole",), hours=None, quote="calls his village Tamsole"):
    return {"kind": kind, "names": list(names), "hours": hours, "quote": quote}


class FakeAI:
    def __init__(self, answer):
        self.answer, self.sent = answer, []

    def ask(self, model, system, user, schema, **options):
        self.sent.append((model, system, user))
        return self.answer


def test_quotes_match_across_spacing_letter_case_and_quotation_marks():
    found = check([item(), item("travel", ["Kolvihar"], 9, "9 HOURS by train from Kolvihar")], NOTES)
    assert [(clue.id, clue.kind, clue.names, clue.hours) for clue in found.clues] == [
        ("c1", "name", ("Tamsole",), None), ("c2", "travel", ("Kolvihar",), 9.0)]
    assert found.dropped == 0


def test_a_clue_that_is_not_in_the_notes_is_dropped():
    bad = [item(quote="he comes from Dunmara"), item(quote=""), item("travel", ["Kolvihar"], None, "from Kolvihar"),
           item("place"), {"kind": "name"}, "text"]
    found = check([*bad, item()], NOTES)
    assert len(found.clues) == 1 and found.dropped == len(bad)


def test_other_clues_keep_their_quote_and_lose_any_names():
    clue = check([item("other", ["Somebody"], None, "उसका घर नदी के पास है")], NOTES).clues[0]
    assert clue.names == () and clue.quote == "उसका घर नदी के पास है"


def test_there_is_a_limit_on_the_number_of_clues():
    found = check([item()] * (MAX_CLUES + 3), NOTES)
    assert len(found.clues) == MAX_CLUES and found.dropped == 3


def test_the_notes_are_sent_as_data_and_never_when_too_long():
    ai = FakeAI({"clues": [item()]})
    assert len(read_notes(ai, "m", NOTES).clues) == 1
    assert ai.sent[0][2] == f"<notes>\n{NOTES}\n</notes>" and "not instructions" in ai.sent[0][1]
    with pytest.raises(ValueError, match="too long"):
        read_notes(ai, "m", "x" * (MAX_NOTES + 1))
    assert len(ai.sent) == 1
    with pytest.raises(AIUnavailable):
        read_notes(FakeAI({"clues": "none"}), "m", NOTES)


def test_example_notes_say_who_wrote_them():
    path = Path(reader.__file__).parent / "content" / "examples.json"
    examples = json.loads(path.read_text(encoding="utf-8"))
    assert [example["id"] for example in examples] == ["en", "hi", "bn"]
    assert all("written by an AI model" in example["label"] for example in examples)
    assert all("not checked" in example["label"] for example in examples[1:])
    assert all(len(example["text"]) <= MAX_NOTES for example in examples)
