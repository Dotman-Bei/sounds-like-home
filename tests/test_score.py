import numpy as np
import pytest

from slh.clues import Clue
from slh.grid import Grid
from slh.score import FARTHEST_KM, Fit, Scorer, Unscored, contribution
from tests.small import SETTINGS, model, places

P = places()
SCORER = Scorer(P, model(), SETTINGS)
ALL = len(P)


def number(name: str, nth: int = 0) -> int:
    return [i for i in range(ALL) if P.display(i) == name][nth]


def fit(kind, *names, hours=None, count=ALL):
    return SCORER.fit(Clue("c1", kind, names, hours), count)


def test_grid_pull_falls_smoothly_with_distance():
    grid = Grid(0.1)
    out = grid.spread(np.array([25.05]), np.array([80.05]), np.array([1.0]), 30.0)
    at = lambda lat, lon: out[grid.cells(np.array([lat]), np.array([lon]))][0]
    assert at(25.05, 80.05) == pytest.approx(1)
    assert 1 > at(25.25, 80.05) > at(25.45, 80.05) > 0
    assert at(25.35, 80.05) == pytest.approx(np.exp(-0.5 * (33.4 / 30) ** 2), abs=0.02)
    assert at(25.05, 80.38) == pytest.approx(np.exp(-0.5 * (30.2 / 30) ** 2), abs=0.03)
    assert at(35, 90) == 0


def test_name_uses_the_closest_remembered_version_and_other_spellings():
    value = fit("name", "Zzzz", "Nilgaon").value
    assert value[number("Nilgaon")] == pytest.approx(1)
    assert 0 < value[number("Neelgaon")] < 1
    assert fit("name", "Newname").value[number("Oldname")] == pytest.approx(1)


def test_near_falls_with_distance_and_reaches_natural_features():
    near = fit("near", "Birpat")
    assert near.value[number("Birpat")] > 0.9 > near.value[number("Tamsol")]
    assert fit("near", "Sona Nadi").value[number("Neelgaon")] > 0.8
    assert near.unknown[number("Neelgaon", 2)] and not near.unknown[number("Birpat")]


def test_near_with_a_time_reaches_further():
    assert fit("near", "Birpat", hours=3).value[number("Tamsol")] > fit("near", "Birpat").value[number("Tamsol")]


def test_near_never_reaches_across_the_country():
    far = fit("near", "Birpat", hours=200)
    assert far.detail["reach"] == FARTHEST_KM and far.value[number("Dunmara", 1)] < 0.01


def test_travel_uses_direct_trains_and_estimates_the_rest():
    travel = fit("travel", "Kolvihar", hours=8)
    assert travel.value[number("Birpat", 0)] == pytest.approx(1, abs=0.01)  # 10 - 2 hours by train
    assert 0.9 < travel.value[number("Tamsol Jn")] < 1  # 10 hours
    assert 0 < travel.value[number("Dunmara", 0)] < 1  # no direct train


def test_region_is_full_inside_and_falls_outside():
    region = fit("region", "Eastdist district")
    assert region.value[number("Neelgaon")] == 1
    assert region.value[number("Dunmara", 1)] < 0.01
    assert fit("region", "Old South").value[number("Dunmara", 1)] == 1
    assert fit("region", "Southdisd").value[number("Dunmara", 1)] == 1  # misheard: closest main name


def test_region_counts_an_official_village_whose_position_is_not_known():
    west, east = fit("region", "Westdist"), fit("region", "Eastdist")
    lost = number("Neelgaon", 2)
    assert west.value[lost] == 1 and not west.unknown[lost] and east.unknown[lost]


def test_unknown_region_is_used_as_a_nearby_place():
    assert fit("region", "Birpat").detail["as_near"]


def test_guess_is_looked_up_inside_its_district():
    guess = fit("guess", "Nilgaon, Southdist, Lowland", "nonsense")
    assert guess.value[number("Nilgaon", 1)] > 0.9 and guess.value[number("Nilgaon", 0)] < 0.01
    with pytest.raises(Unscored):
        fit("guess", "Nowhere, Nodistrictatall, Lowland")


@pytest.mark.parametrize("clue", [Clue("a", "other"), Clue("a", "name", ("123",)), Clue("a", "travel", ("Qqqqqq",), 3)])
def test_clues_that_cannot_be_scored_say_why(clue):
    with pytest.raises(Unscored, match=r"\w+ .*\."):
        SCORER.fit(clue, ALL)


@pytest.mark.parametrize(("kind", "names", "hours"), [
    ("name", ("Nilgaon",), None), ("near", ("Birpat",), 1), ("travel", ("Kolvihar",), 8), ("region", ("Lowland",), None),
])
def test_no_clue_can_rule_a_place_out(kind, names, hours):
    result = SCORER.fit(Clue("c1", kind, names, hours), ALL)
    added = contribution(result, 0.2)
    assert np.isfinite(added).all()
    average = result.value[~result.unknown].mean() if result.unknown is not None else result.value.mean()
    assert added.min() >= np.log(0.2 * average) - 1e-4


def test_unknown_position_neither_helps_nor_harms():
    value = np.array([1.0, 0.0, 0.0], np.float32)
    added = contribution(Fit(Clue("a", "near", ("x",)), value, np.array([False, False, True])), 0.2)
    assert added[0] > added[2] > added[1]
    assert np.exp(added[2]) == pytest.approx(np.exp(added[:2]).mean())


def test_clue_checks():
    for bad in (("name", (), None), ("travel", ("x",), None), ("near", ("x",), 0), ("language", ("x",), None)):
        with pytest.raises(ValueError):
            Clue("a", *bad)
