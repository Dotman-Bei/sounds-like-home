import pytest

from slh.text import WIDTH, encode, normalise, romanise


@pytest.mark.parametrize(("name", "expected"), [
    ("Rāmpur (CT)", "rampur"), ("New Delhi-1", "newdelhi"), ("", ""), ("St. Mary's", "stmarys"),
])
def test_latin_names(name, expected):
    assert normalise(name) == expected


@pytest.mark.parametrize(("name", "expected"), [
    ("सहारनपुर", "saharanpur"), ("कोलकाता", "kolkata"), ("রামপুরহাট", "rampurhat"), ("ਰਾਜਪੁਰਾ", "rajpura"),
    ("ભરૂચ", "bharuch"), ("ଓଡ଼ିଶା", "orisha"), ("சென்னை", "chennai"), ("హైదరాబాద్", "haidarabad"),
    ("ಕಾರವಾರ", "karavara"), ("കൊല്ലം", "kollam"),
])
def test_names_in_nine_indian_scripts(name, expected):
    assert normalise(name) == expected


def test_latin_text_is_not_changed_by_romanise():
    assert romanise("Ākampur, Unnao") == "Ākampur, Unnao"


def test_long_names_are_cut_not_dropped():
    assert normalise("a" * 40) == "a" * WIDTH


def test_encode():
    letters, lengths = encode(["ab", "", "z"])
    assert lengths.tolist() == [2, 0, 1]
    assert letters[:, :3].tolist() == [[1, 2, 0], [0, 0, 0], [26, 0, 0]]
