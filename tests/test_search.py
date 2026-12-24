import numpy as np

from slh.search import NameIndex
from slh.text import encode
from tests.small import model

NAMES = sorted({"rampur", "ramgarh", "sitapur", "neelgaon", "nilgaon", "kolvihar", "birpat", "tamsol", "dunmara",
                "sonanadi", "kalihill", "oldname", "newname", "x"})


def index() -> NameIndex:
    return NameIndex(*encode(NAMES), model())


def test_candidates_hold_the_closest_names():
    found = index().candidates("nilgaun", 3)
    assert len(found) == 3
    assert {"neelgaon", "nilgaon"} <= {NAMES[i] for i in found}


def test_vowel_changes_do_not_hide_a_name():
    assert NAMES.index("kolvihar") in index().candidates("kulwahir", 2)


def test_search_gives_the_same_distances_as_the_model():
    names, distance = index().search("neelgaun", 5)
    full = model().distance("neelgaun", *encode(NAMES))
    assert np.allclose(distance, full[names])
    assert NAMES[names[np.argmin(distance)]] == "neelgaon"


def test_asking_for_more_than_there_are_returns_all():
    assert len(index().candidates("rampur", 1000)) == len(NAMES)


def test_index_is_the_same_when_built_in_pieces(monkeypatch):
    whole = index()._tables
    monkeypatch.setattr("slh.search.CHUNK", 4)
    for one, other in zip(whole, index()._tables):
        assert all(np.array_equal(a, b) for a, b in zip(one, other))
