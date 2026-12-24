from tools.build_geonames import feature_kind, short
from tools.build_rail import match_name
from tools.names import OUT, tidy


def test_names_are_tidied_for_display():
    assert tidy("JAMMU AND KASHMIR") == "Jammu and Kashmir" and tidy("Rāmpur  Hat") == "Rāmpur Hat"
    assert short("State of Bihar") == "Bihar" and short("District Rampur") == "Rampur" == short("Rampur District")
    assert match_name("KHANPUR JN") == "KHANPUR" and match_name("Halt") == "Halt"


def test_natural_features_are_sorted_into_kinds():
    assert [feature_kind(code) for code in ("STM", "LK", "HLL", "FRST")] == [0, 1, 2, 3]


def test_the_first_four_files_are_built():
    assert all((OUT / f"{stem}.npz").exists() for stem in ("geonames", "natural", "stations", "routes"))
