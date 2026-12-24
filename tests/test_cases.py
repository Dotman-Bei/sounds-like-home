"""Checks on the committed case lists. Nothing here runs a new case or the Lion case."""

import json
from dataclasses import replace

import numpy as np
import pytest

from eval import cases
from eval.cases import FOLDER, Home
from eval.hits import guess_hits, hit_places
from slh.guesses import Locator
from tests.small import model, places

P = places()


def home(**changes) -> Home:
    base = dict(name="Nilgaon", also=(), sub_district=None, district="Eastdist", state="Upland", lat=25.12, lon=80.12,
                position="exact")
    return Home(**{**base, **changes})


def test_every_case_has_a_place_clue_a_home_and_a_source():
    for name, count in (("new", 18), ("tuning", 6), ("lion", 1)):
        chosen = cases.load(name)
        assert len(chosen) == count
        for case in chosen:
            assert any(clue.kind != "other" for clue in case.clues)
            assert case.home.district and case.home.state and case.raw["sources"]


def test_only_the_new_cases_count():
    for name in cases.SETS:
        body = json.loads((FOLDER / f"{name}.json").read_text(encoding="utf-8"))
        assert body["counted_in_claim"] == (name == "new")


def test_unknown_set():
    with pytest.raises(ValueError):
        cases.load("other")


def test_hits_are_places_within_30_km():
    hits = {P.display(place) for place in hit_places(P, home())}
    assert {"Nilgaon", "Neelgaon", "Tamsol"} <= hits and "Birpat" not in hits and "Dunmara" not in hits


def test_places_in_the_reported_sub_district_also_count():
    named = replace(P, labels=[P.labels[0], ["Hillblock", "Westdist", "Upland"], P.labels[2]])
    far = hit_places(named, home(sub_district="Hill Block", district="Westdist", lat=30.0, lon=90.0))
    assert {P.display(place) for place in far} == {"Kolvihar", "Neelgaon"}


def test_ai_guess_is_judged_by_map_or_by_name_and_district():
    locator = Locator(P, model(), 8.0)
    guess = lambda place, district, state="Upland": {"place": place, "district": district, "state": state}
    assert guess_hits(locator, guess("Tamsol", "Eastdist"), home())  # another place, 16 km away
    assert not guess_hits(locator, guess("Kolvihar", "Westdist"), home())
    unmapped = home(name="Zirakpura", lat=10.0, lon=90.0)  # a home that our map does not have
    assert guess_hits(locator, guess("Zirakpur", "Eastdist"), unmapped)
    assert not guess_hits(locator, guess("Zirakpur", "Westdist"), unmapped)
    assert not guess_hits(locator, guess("", ""), unmapped)


def test_an_ai_guess_in_the_reported_sub_district_also_counts():
    named = replace(P, labels=[P.labels[0], ["Hillblock", "Westdist", "Upland"], P.labels[2]])
    locator, guess = Locator(named, model(), 8.0), {"place": "Kolvihar", "district": "Westdist", "state": "Upland"}
    far = home(sub_district="Hill Block", district="Westdist", lat=30.0, lon=90.0)
    assert guess_hits(locator, guess, far) and not guess_hits(locator, guess, replace(far, sub_district="Otherblock"))


def test_home_positions_are_in_india():
    for name in cases.SETS:
        for case in cases.load(name):
            assert 6 < case.home.lat < 37.5 and 68 < case.home.lon < 98 and not np.isnan(case.home.lat)
