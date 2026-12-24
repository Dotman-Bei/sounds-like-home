"""Add the clues up, put the places in order and fold close, similar-sounding neighbours into one line."""

from dataclasses import dataclass, field

import numpy as np

from slh.clues import Clue
from slh.geo import distance_km
from slh.places import OFFICIAL, SUB_DISTRICT
from slh.score import Fit, Scorer, Unscored, contribution

LEADERS = 2000  # best places that are looked at when folding
SAME_SPOT = 0.1  # degrees; the same name inside this square is one village listed by several sources


@dataclass
class Line:
    lead: int
    members: list[int] = field(default_factory=list)  # folded places, best first, without the lead


@dataclass
class Ranking:
    count: int
    score: np.ndarray
    fits: list[Fit]
    unused: list[tuple[Clue, str]]
    order: np.ndarray  # the best places, best first
    total: float  # weight of all places, counting a village listed by several sources once
    top: float  # highest score

    def share(self, place: int) -> float:
        return float(np.exp(self.score[place] - self.top) / self.total)

    def position(self, places: np.ndarray) -> int | None:
        """Rank of the best of these places among all places, without folding. 1 is first."""
        if not len(places) or not self.fits:
            return None
        best = float(self.score[places].max())
        ahead = int(np.sum(self.score > best + 1e-4))
        level = int(np.sum(np.abs(self.score - best) <= 1e-4))
        listed = np.flatnonzero(np.isin(self.order, places))
        # Among equal scores, use the order shown to the user where there is one, else the middle.
        return int(listed[0]) + 1 if len(listed) else ahead + (level + 1) // 2


class Shortlister:
    def __init__(self, scorer: Scorer):
        self.scorer, self.places, self.settings = scorer, scorer.places, scorer.settings

    def rank(self, clues: list[Clue], count: int) -> Ranking:
        score = np.zeros(count, np.float32)
        fits, unused = [], []
        for clue in clues:
            try:
                fit = self.scorer.fit(clue, count)
            except Unscored as reason:
                unused.append((clue, str(reason)))
                continue
            kind = "near" if fit.detail.get("as_near") else clue.kind
            score += contribution(fit, self.settings.wrong(kind))
            fits.append(fit)
        top = float(score.max()) if count else 0.0
        order = self.best(score) if fits else np.empty(0, np.int64)
        return Ranking(count, score, fits, unused, order, self._total(score, order, top), top)

    def best(self, score: np.ndarray) -> np.ndarray:
        """Highest scores first. Equal scores: more people, then a better-known position."""
        size = min(LEADERS, len(score))
        cut = np.partition(score, len(score) - size)[len(score) - size]
        found = np.flatnonzero(score >= cut)
        level = np.round(score[found].astype(np.float64), 4)
        keys = (found, self.places.known[found], -self.places.people[found].astype(np.int64), -level)
        return found[np.lexsort(keys)][:size]

    def _total(self, score: np.ndarray, order: np.ndarray, top: float) -> float:
        everyone = float(np.sum(np.exp(score.astype(np.float64) - top)))
        if not len(order):
            return max(everyone, 1e-300)
        weight = np.exp(score[order].astype(np.float64) - top)
        square = np.stack([self.places.name[order], np.nan_to_num(self.places.lat[order] / SAME_SPOT).astype(int),
                           np.nan_to_num(self.places.lon[order] / SAME_SPOT).astype(int)], axis=1)
        _, first = np.unique(square, axis=0, return_index=True)  # first is also the heaviest
        return everyone - float(weight.sum()) + float(weight[first].sum())

    def lines(self, ranking: Ranking, size: int) -> list[Line]:
        """The first `size` lines. A line's score is its lead's score, never the sum of its places."""
        places, order = self.places, ranking.order
        free = np.ones(len(order), bool)
        lines: list[Line] = []
        for spot in range(len(order)):
            if len(lines) == size:
                break
            if not free[spot]:
                continue
            free[spot] = False
            lead = int(order[spot])
            rest = order[free]
            away = distance_km(places.lat[lead], places.lon[lead], places.lat[rest], places.lon[rest])
            close = np.nan_to_num(away, nan=np.inf) <= self.settings.fold_km
            if places.source[lead] == OFFICIAL and places.known[lead] >= SUB_DISTRICT:
                close |= (places.source[rest] == OFFICIAL) & (places.label[rest] == places.label[lead])
            near = np.flatnonzero(free)[close]
            names = places.name[order[near]]
            distance = self.scorer.model.distance(places.spelling(places.name[lead]), places.letters[names],
                                                  places.lengths[names])
            joined = near[distance <= self.settings.fold_sound]
            free[joined] = False
            lines.append(Line(lead, [int(place) for place in order[joined]]))
        return lines
