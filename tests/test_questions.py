from dataclasses import replace

import pytest

from slh.questions import QUESTIONS, Asker, spread
from tests.small import places

P = places()
ASK = Asker(P)
LEADS = [4, 7]  # Tamsol in the north, Dunmara in the south


def test_spread():
    assert spread(["a", "a"], [1, 1]) == 0
    assert spread(["a", "b"], [1, 1]) == pytest.approx(0.693, abs=0.001)
    assert spread(["a", "b"], [0.99, 0.01]) < 0.1


def test_picks_the_question_most_likely_to_help():
    question = ASK.next(LEADS, [0.5, 0.5], set())
    assert question["id"] == "town" and question["answer_kind"] == "near"
    assert question["why"] == "The leading places have 2 different nearest big towns."


def test_skips_questions_already_asked():
    skipped: set[str] = set()
    while question := ASK.next(LEADS, [0.5, 0.5], skipped):
        skipped.add(question["id"])
    assert skipped == {question.id for question in QUESTIONS}


def test_no_question_when_no_answer_would_help():
    assert ASK.next([4], [1.0], set()) is None
    assert ASK.next([4, 8], [0.5, 0.5], {"water"}) is None  # neighbours: same town, state and district


def test_one_state_spelled_in_two_ways_is_one_state():
    accents = replace(P, labels=[P.labels[0], ["", "Westdist", "Uplānd"], P.labels[2]])
    assert Asker(accents)._state([4, 6, 7]) == [("upland",), ("upland",), ("lowland",)]


def test_a_place_without_a_position_is_not_put_near_any_town():
    lost = len(P) - 1
    assert ASK._town([4, lost])[1] is None and ASK._train([4, lost]) == [0, None]
    question = ASK.next([4, lost], [0.5, 0.5], {"state", "district", "train", "water"})
    assert question["why"] == "The leading places do not all share the same nearest big towns."


def test_questions_are_open_and_never_name_a_place():
    places = {P.display(i).lower() for i in range(len(P))}
    for question in QUESTIONS:
        assert question.text.endswith("?")
        assert not question.text.lower().startswith(("was it", "is it", "did you live in"))
        assert not any(name in question.text.lower() for name in places)
