import random

import numpy as np
import pytest

from slh.settings import SOUND
from slh.sound import SoundModel, plain_model
from slh.text import encode
from tools.fit_sound import fit
from tools.spelling_pairs import SHARES, load, part_of, split

NAMES = ["rampur", "rampoor", "ramgarh", "sitapur", ""]


def test_plain_model_is_ordinary_edit_distance():
    distance = plain_model().distance("rampur", *encode(NAMES))
    assert distance.tolist() == [0, 2, 3, 4, 6]


def test_swaps_missing_letters_and_doubles():
    swap = np.full((28, 28), 9.0, np.float32)
    np.fill_diagonal(swap, 0)
    swap[21, 15] = swap[15, 21] = 1.5  # o and u
    gap = np.full(28, 4.0, np.float32)
    gap[27] = 0.5
    model = SoundModel(swap, gap)
    assert model.between("rampur", "rampoor") == pytest.approx(2.0)
    assert model.between("rampoor", "rampur") == pytest.approx(2.0)
    assert model.between("rampur", "ramur") == pytest.approx(4.0)


def test_fit_learns_a_common_swap_and_ignores_unrelated_names():
    pick = random.Random(1)
    word = lambda: "".join(pick.choice("aeiou") if i % 2 else pick.choice("bdgkmnprst") for i in range(8))
    words = [word() for _ in range(500)]
    respelt = [(w, w.replace("i", "e", 1)) for w in words[:400] if "i" in w]
    unrelated = [(w, word()) for w in words[400:]]
    model, about = fit(respelt + unrelated, rounds=8)
    assert model.swap[5, 9] < 2.5 < model.swap[2, 20]  # e for i is cheap, b for t is not
    assert model.between("rampur", "rampur") == 0
    assert 0.5 < about["respelling_share"] < 0.95


def test_split_is_by_place_and_keeps_shared_spellings_out_of_fitting():
    pairs = [(str(i), f"name{chr(97 + i % 26)}{chr(97 + i // 26)}", "other") for i in range(600)]
    pairs += [(str(i + 1000), *pair[1:]) for i, pair in enumerate(pairs)]
    parts = split(pairs)
    assert not parts["held_out"]  # every pair here holds the word "other"
    pairs = [(place, name, name + "a") for place, name, _ in pairs]
    parts = split(pairs)
    held, used = ({word for part in names for pair in parts[part] for word in pair[1:]}
                  for names in (["held_out"], ["fit", "settings"]))
    assert held and not held & used
    assert all(part_of(pair[0]) == part for part, rows in parts.items() for pair in rows)
    assert sum(SHARES.values()) == pytest.approx(1)


def test_committed_model_was_fitted_on_the_fitting_pairs_only():
    model = SoundModel.load(SOUND)
    assert model.between("rampur", "rampoor") < model.between("rampur", "ramgarh")
    fitted, held = ({spelling for pair in load(part) for spelling in pair} for part in ("fit", "held_out"))
    assert len(load("held_out")) > 2000 and not fitted & held
