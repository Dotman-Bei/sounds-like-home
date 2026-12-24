import numpy as np
import pytest

from tools.build_osm import DISTRICT, NOWHERE, SUB_DISTRICT, village_centres
from tools.names import OUT


def test_official_villages_use_the_best_centre_available():
    areas = {("up", "agra", "bah"): [(27.0, 78.0), (27.2, 78.2)], ("up", "agra", "etmadpur"): [(28.0, 79.0)]}
    position, quality = village_centres([["Bah", "Agra", "UP"], ["Unknown", "Agra", "UP"], ["X", "Y", "Nowhere"]], areas)
    assert quality.tolist() == [SUB_DISTRICT, DISTRICT, NOWHERE]
    assert position[0] == pytest.approx([27.1, 78.1]) and np.isnan(position[2]).all()


def test_openstreetmap_data_stays_in_its_own_file():
    for stem in ("geonames", "lgd", "natural", "osm", "routes", "stations"):
        with np.load(OUT / f"{stem}.npz") as archive:
            assert (stem == "osm") == any(key.startswith("lgd_") for key in archive.files)
    with np.load(OUT / "lgd.npz") as official:
        assert "lat" not in official.files
