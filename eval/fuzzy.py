"""The baseline: ordinary fuzzy search, meaning plain edit distance over the same places."""

import numpy as np

from slh.clues import Clue
from slh.places import EXACT, Places
from slh.score import FINE
from slh.shortlist import Ranking, Shortlister
from slh.text import encode, normalise

NEARBY_KM = 50.0
CHUNK = 20_000  # small enough to stay in the processor's cache


def edit_distance(query: str, letters: np.ndarray, lengths: np.ndarray) -> np.ndarray:
    """Levenshtein distance from `query` to every name at once (Myers' bit-parallel method)."""
    if not query:
        return lengths.astype(np.int16)
    parts = range(0, len(lengths), CHUNK)
    return np.concatenate([_edit_distance(query, letters[i : i + CHUNK], lengths[i : i + CHUNK]) for i in parts])


def _edit_distance(query: str, letters: np.ndarray, lengths: np.ndarray) -> np.ndarray:
    size = len(query)
    one = np.uint64(1)
    mask = np.uint64((1 << size) - 1)
    has = np.zeros(27, np.uint64)
    for place, letter in enumerate(encode([query])[0][0, :size]):
        has[letter] |= np.uint64(1 << place)
    last = np.uint64(size - 1)
    plus = np.full(len(lengths), mask, np.uint64)
    minus = np.zeros(len(lengths), np.uint64)
    score = np.full(len(lengths), size, np.int16)
    for column in range(int(lengths.max(initial=0))):
        equal = has[letters[:, column]]
        vertical = equal | minus
        across = (((equal & plus) + plus) ^ plus) | equal
        up = minus | ~(across | plus)
        down = plus & across
        going = column < lengths
        score += (((up >> last) & one).astype(np.int16) - ((down >> last) & one).astype(np.int16)) * going
        up = (up << one) | one
        down = down << one
        plus = (down | ~(vertical | up)) & mask
        minus = up & vertical & mask
    return score


class FuzzySearch:
    """Order places by edit distance to the name. Other clues only break ties, as in a search box with filters."""

    def __init__(self, places: Places, shortlister: Shortlister):
        self.places, self.shortlister = places, shortlister

    def _closest(self, heard: list[str]) -> np.ndarray:
        by_name = np.min([edit_distance(normalise(name), self.places.letters, self.places.lengths)
                          for name in heard], axis=0)
        away = by_name[self.places.name]
        np.minimum.at(away, self.places.alias_place, by_name[self.places.alias_name])
        return away

    def rank(self, clues: list[Clue]) -> Ranking:
        places = self.places
        near = [clue for clue in clues if clue.kind == "near"]
        name = [clue for clue in clues if clue.kind == "name"] or near  # else type in the other place they named
        score = np.zeros(len(places), np.float32)
        for clue in name:
            score -= self._closest(list(clue.names))
        for clue in (clue for clue in clues if clue.kind == "region"):
            wanted = {normalise(spelling) for spelling in clue.names}
            labels = [index for index, (_, district, state) in enumerate(places.labels)
                      if wanted & {normalise(district), normalise(state)}]
            score += 0.4 * np.isin(places.label, labels) / max(1, sum(c.kind == "region" for c in clues))
        for clue in near:
            away = self._closest(list(clue.names))
            best = np.flatnonzero((away == away[places.known == EXACT].min()) & (places.known == EXACT))
            pull = FINE.spread(places.lat[best], places.lon[best], np.ones(len(best)), NEARBY_KM)
            row, column = FINE.cells(places.lat, places.lon)
            score += 0.4 * pull[row, column] * (places.known <= 1) / len(near)
        order = self.shortlister.best(score)
        return Ranking(len(places), score, [None], [], order, 1.0, float(score.max()))
