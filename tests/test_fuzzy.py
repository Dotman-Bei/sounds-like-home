import numpy as np
import pytest

from eval.fuzzy import FuzzySearch, edit_distance
from eval.measure import where
from eval.spellings import middle_rank, summary
from eval.tune import loss
from slh.clues import Clue
from slh.sound import plain_model
from slh.text import encode
from tests.small import engine
from tests.test_cases import home

ENGINE = engine()
FUZZY = FuzzySearch(ENGINE.places, ENGINE.shortlister)
WORDS = ["rampur", "rampoor", "a", "", "sitapur", "qwertyuiopasdfghjklzxcvb", "nilgaon"]


@pytest.mark.parametrize("query", ["rampur", "x", "nilgaun", "abcdefghijklmnopqrstuvwx"])
def test_edit_distance_matches_the_slow_way(query):
    letters, lengths = encode(WORDS)
    assert edit_distance(query, letters, lengths).tolist() == plain_model().distance(query, letters, lengths).tolist()


def test_edit_distance_of_nothing_is_the_length():
    assert edit_distance("", *encode(WORDS)).tolist() == [len(word) for word in WORDS]


def test_other_clues_only_break_ties():
    clues = [Clue("a", "name", ("Nilgaon",)), Clue("b", "region", ("Southdist",))]
    order = FUZZY.rank(clues).order
    shown = [ENGINE.places.display(place) for place in order[:2]]
    assert shown == ["Nilgaon", "Nilgaon"]
    assert ENGINE.places.label[order[0]] == 2 and ENGINE.places.label[order[1]] == 0


def test_without_a_name_the_nearby_place_is_searched():
    assert ENGINE.places.display(FUZZY.rank([Clue("a", "near", ("Birpat",))]).order[0]) == "Birpat"


def test_where_reports_both_ranks():
    class OneCase:
        home = home()

    found = where(ENGINE, ENGINE.rank([Clue("a", "name", ("Nilgaon",)), Clue("b", "region", ("Eastdist",))], "places"),
                  OneCase)
    assert found["folded"] == 1 and found["unfolded"] == 1 and found["first"] == "Nilgaon, Eastdist, Upland"


def test_names_at_the_same_distance_share_the_middle_rank():
    distance = np.array([1, 2, 2, 2, 5], np.float32)
    assert middle_rank(distance, 0) == 1 and middle_rank(distance, 2) == 3 and middle_rank(distance, 4) == 5


def test_summary_and_loss():
    assert summary([1, 3, 40, None, 200]) == {"top1": 1, "top10": 2, "top50": 3}
    assert loss([1, 4], 1000) == 1.0 and loss([None], 1024) == 10.0
