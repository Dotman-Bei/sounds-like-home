import numpy as np
import pytest

from slh.blob import Strings, pack, pack_json, unpack_json
from slh.geo import distance_km, unit_vectors


def test_one_degree_north_is_111_km():
    assert distance_km(20, 78, 21, 78) == pytest.approx(111.2, abs=0.2)
    assert distance_km(20, 78, np.array([20, 21]), 78).round().tolist() == [0, 111]


def test_unit_vectors_have_length_one():
    assert np.linalg.norm(unit_vectors([10, 30], [70, 90]), axis=1) == pytest.approx([1, 1])


def test_packed_texts_come_back():
    texts = Strings(pack(["Rāmpur", "", "two\nlines", "आगरा"]))
    assert len(texts) == 4
    assert [texts[i] for i in range(4)] == ["Rāmpur", "", "two lines", "आगरा"] == texts.all()
    with pytest.raises(IndexError):
        texts[4]


def test_packed_json_comes_back():
    assert unpack_json(pack_json([["ā", 1]])) == [["ā", 1]]
