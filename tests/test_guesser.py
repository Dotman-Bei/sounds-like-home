from slh.clues import Clue
from slh.guesser import GUESSES, ask_for_guesses, describe


class FakeAI:
    def __init__(self, answer):
        self.answer, self.sent = answer, []

    def ask(self, model, system, user, schema, **options):
        self.sent.append(user)
        return self.answer


def guess(place):
    return {"place": place, "district": "Eastdist", "state": "Upland"}


def test_the_ai_gets_every_clue_in_plain_words():
    clues = [Clue("a", "name", ("Tamsole", "Tamsal")), Clue("b", "near", ("Birpat",), 1), Clue("c", "travel", ("Kolvihar",), 9),
             Clue("d", "region", ("Upland",)), Clue("e", "other", quote="a red temple"), Clue("f", "guess", ("X, Y, Z",))]
    ai = FakeAI({"guesses": [guess(f"Place {number}") for number in range(12)] + [guess(" "), "text"]})
    found = ask_for_guesses(ai, "m", clues)
    assert len(found) == GUESSES and found[0]["place"] == "Place 0"
    for words in ('"Tamsole" or "Tamsal"', '"Birpat", about 1 hours away', '9 hours by train from "Kolvihar"', '"Upland"',
                  "a red temple"):
        assert words in ai.sent[0]
    assert "X, Y, Z" not in ai.sent[0]
    assert describe(clues[3]).startswith("They said it is in")
