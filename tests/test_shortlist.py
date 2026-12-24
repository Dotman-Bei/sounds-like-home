from dataclasses import replace

import numpy as np
import pytest

from slh.blob import Strings, pack
from slh.clues import Clue
from slh.engine import Engine
from tests import small
from tests.small import engine

ENGINE = engine()
P = ENGINE.places
NAME = Clue("c1", "name", ("Nilgaon",))
EAST = Clue("c2", "region", ("Eastdist",))
WRONG = Clue("c3", "region", ("Westdist",))


def names(answer: dict) -> list[str]:
    return [line["place"]["name"] for line in answer["lines"]]


def test_clues_add_up():
    answer = ENGINE.shortlist([NAME, EAST])
    first = answer["lines"][0]
    assert first["place"]["name"] == "Nilgaon" and first["place"]["district"] == "Eastdist"
    assert answer["used"] == ["c1", "c2"] and answer["too_little"] is None and answer["searched"] == len(P)


def test_a_wrong_clue_lowers_a_place_but_never_removes_it():
    ranking = ENGINE.rank([NAME, WRONG], "places")
    assert np.isfinite(ranking.score).all()
    assert names(ENGINE.shortlist([NAME, WRONG]))[0] == "Nilgaon"


def test_places_fold_only_when_close_and_similar():
    lines = ENGINE.shortlist([NAME, EAST])["lines"]
    folded = [item["place"]["name"] for item in lines[0]["folded"]]
    assert folded == ["Neelgaon"]  # 3 km away and close in sound
    others = [line["place"] for line in lines[1:]]
    assert any(place["name"] == "Nilgaon" and place["district"] == "Southdist" for place in others)  # same name, far away
    assert any(place["name"] == "Neelgaon" and place["position"] == "sub-district" for place in others)  # 42 km away


def test_a_line_scores_as_its_lead_not_as_a_sum():
    ranking = ENGINE.rank([NAME, EAST], "places")
    line = ENGINE.shortlister.lines(ranking, 10)[0]
    assert ranking.score[line.lead] == ranking.score[[line.lead, *line.members]].max()
    assert ENGINE.shortlist([NAME, EAST])["lines"][0]["share"] == pytest.approx(ranking.share(line.lead), abs=1e-5)


def test_folded_places_carry_their_own_evidence():
    folded = ENGINE.shortlist([NAME, EAST])["lines"][0]["folded"][0]
    assert [item["clue_id"] for item in folded["evidence"]] == ["c1", "c2"]
    assert "Neelgaon" in folded["evidence"][0]["text"]


def test_shares_are_at_most_one():
    answer = ENGINE.shortlist([NAME, EAST])
    assert 0 < sum(line["share"] for line in answer["lines"]) <= 1


def test_stations_scope_gives_one_weight_per_station():
    answer = ENGINE.shortlist([Clue("c1", "name", ("Birpat",))], "stations")
    assert len(answer["weights"]) == P.station_count == answer["searched"]
    assert min(answer["weights"]) >= 0 and np.argmax(answer["weights"]) == 1
    assert answer["lines"][0]["place"]["station_code"] == "BPT"
    assert "weights" not in ENGINE.shortlist([NAME])


def test_position_counts_places_ahead():
    ranking = ENGINE.rank([NAME, EAST], "places")
    assert ranking.position(ranking.order[:1]) == 1
    assert ranking.position(ranking.order[4:6]) == 5
    assert ranking.position(np.array([], int)) is None


def test_too_little_to_go_on():
    assert "Add a clue" in ENGINE.shortlist([])["too_little"]
    assert "only one clue" in ENGINE.shortlist([NAME])["too_little"]


def test_unused_clues_are_listed_with_a_reason():
    answer = ENGINE.shortlist([NAME, Clue("c9", "other", quote="spoke Bangla")])
    assert answer["unused"] == [{"clue_id": "c9", "reason": "Kept as a note. The ranking does not use this kind of clue."}]


@pytest.mark.parametrize(("clue", "place", "support", "words"), [
    (NAME, "Nilgaon", "for", "matches"),
    (Clue("c1", "name", ("Newname",)), "Oldname", "for", "also written “Newname”"),
    (Clue("c1", "near", ("Birpat",)), "Birpat", "for", "sounds like “Birpat”"),
    (Clue("c1", "near", ("Birpat",)), "Dunmara", "against", "Nothing close by"),
    (Clue("c1", "near", ("Sona Nadi",)), "Neelgaon", "for", "(river) is 8 km away"),
    (Clue("c1", "travel", ("Kolvihar",), 8), "Birpat", "for", "Train 101 Upland Mail takes about 8 hours to Kolvihar."),
    (Clue("c1", "travel", ("Kolvihar",), 8), "Oldname", "for", "Nearest station: Dunmara. No direct train"),
    (EAST, "Neelgaon", "for", "In Eastdist."),
    (EAST, "Dunmara", "against", "Outside Eastdist, "),
    (Clue("c1", "guess", ("Birpat, Eastdist, Upland",)), "Birpat", "for", "The AI model's guess"),
])
def test_evidence(clue, place, support, words):
    ranking = ENGINE.rank([clue], "places")
    number = next(i for i in range(P.station_count, len(P)) if P.display(i) == place)
    evidence = ENGINE.explainer.explain(ranking.fits[0], number)
    assert evidence.support == support and words in evidence.text


def test_travel_evidence_says_when_other_trains_take_longer():
    twice = replace(P.routes, station=np.array([0, 1, 2, 1, 2], np.uint16), hours=np.array([0, 2, 10, 0, 20], np.float32),
                    offset=np.array([0, 3, 5], np.int32), trains=Strings(pack(["101 Upland Mail", "102 Slow Mail"])))
    engine = Engine(replace(P, routes=twice), small.model(), small.SETTINGS)
    ranking = engine.rank([Clue("c1", "travel", ("Kolvihar",), 8)], "stations")
    text = engine.explainer.explain(ranking.fits[0], 1).text
    assert "101 Upland Mail takes about 8 hours to Kolvihar, the closest of 2 direct trains (8 to 20 hours)." in text


def test_an_official_village_is_in_its_own_district_even_without_a_position():
    ranking = ENGINE.rank([Clue("c1", "region", ("Westdist",))], "places")
    found = ENGINE.explainer.explain(ranking.fits[0], len(P) - 1)
    assert (found.support, found.text) == ("for", "In Westdist.")


def test_unknown_position_is_said_plainly():
    ranking = ENGINE.rank([Clue("c1", "near", ("Birpat",))], "places")
    assert ENGINE.explainer.explain(ranking.fits[0], len(P) - 1).support == "unknown"


def test_known_clues_are_not_asked_again():
    clues = [Clue("a", "name", ("Nilgaon",)), Clue("b", "region", ("Upland",)), Clue("c", "travel", ("Kolvihar",), 8)]
    ranking = ENGINE.rank(clues, "places")
    assert ENGINE._known(ranking) == {"state", "train"}
    district = ENGINE.rank([Clue("b", "region", ("Eastdist",))], "places")
    assert ENGINE._known(district) == {"district", "state"}
