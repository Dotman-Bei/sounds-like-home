"""Checks on the committed data files."""

import numpy as np

from slh.blob import unpack_json
from slh.places import DATA, EXACT, OFFICIAL, UNKNOWN, join_regions, load

FILES = ["geonames", "lgd", "natural", "osm", "routes", "stations"]


def test_files_are_small_enough_to_commit():
    sizes = [(DATA / f"{stem}.npz").stat().st_size for stem in FILES]
    assert max(sizes) < 50e6 and sum(sizes) < 30e6


def test_everything_loads():
    places = load()
    assert places.station_count == 8697
    assert len(places) > 1_500_000
    assert places.display(0) and places.codes[0]
    assert (places.known[: places.station_count] == EXACT).all()
    assert not np.isnan(places.lat[places.known < UNKNOWN]).any()
    official = places.source == OFFICIAL
    assert (places.known[official] == UNKNOWN).mean() < 0.05
    assert len([region for region in places.regions if region.kind == "state"]) >= 30
    assert len(places.routes.offset) - 1 > 5000 and 20 < places.routes.median_kmh < 60
    spelt = places.spelling(int(places.name[places.station_count]))
    assert spelt.isalpha() and spelt.islower()


def test_regions_take_in_the_labels_of_every_source():
    found = [{"name": "Upland", "kind": "state", "names": ["oldup", "upland"], "labels": [0, 1]},
             {"name": "Lowland", "kind": "state", "names": ["lowland"], "labels": [2]},
             {"name": "East", "kind": "district", "names": ["east", "west"], "labels": [0]},
             {"name": "West", "kind": "district", "names": ["purvi", "west"], "labels": [1]},
             {"name": "East", "kind": "district", "names": ["east"], "labels": [2]}]
    rows = [["", "Other", "Nowhere"], ["", "East", "Uplānd"], ["", "West", "Uplānd"], ["", "East", "Lowland"],
            ["Block", "East", "Upland"], ["Block", "Purvi", "Oldup"], ["Block", "West", "UPLAND"], ["", "", "Lowland"]]
    regions = join_regions(found, rows, first=1)
    assert [sorted(region.labels) for region in regions] == [[1, 2, 4, 5, 6], [3, 7], [1, 4], [2, 5, 6], [3]]


def test_nearly_every_place_is_inside_a_known_district():
    places = load()
    known = np.zeros(len(places.labels), bool)
    for region in places.regions:
        if region.kind == "district":
            known[list(region.labels)] = True
    for start, end in zip(places.starts, places.starts[1:]):
        assert known[places.label[start:end]].mean() > 0.94


def test_labels():
    with np.load(DATA / "osm.npz") as archive:
        assert all(len(row) == 3 for row in unpack_json(archive["labels"]))
