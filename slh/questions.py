"""Pick the one open question whose answer would best separate the places still in the running.

The questions are written in advance. Nothing here is written or chosen by an AI model, and no question
names a candidate place, because that could lead a child to agree with it.
"""

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from slh.geo import distance_km
from slh.places import Places
from slh.text import normalise

BIG_TOWN_PEOPLE = 50_000
FEATURE_KM = 15.0
TRAIN_KM = 300.0  # remembered train times are rough, so they only separate places this far apart
WORTH_ASKING = 0.2


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    answer_kind: str  # the kind of clue an answer becomes
    odds: float  # how likely a useful answer is; our judgement, not a measurement
    splits: str  # what the leading places differ in


QUESTIONS = [
    Question("town", "What was the nearest big town or market called?", "near", 0.6, "nearest big towns"),
    Question("state", "What did people call the wider area or state you lived in?", "region", 0.5, "states"),
    Question("train", "How long was the train journey, and which city did it end in?", "travel", 0.5,
             "parts of the country"),
    Question("water", "Was there a river, lake or hill nearby? What did people call it?", "near", 0.4,
             "rivers, lakes or hills"),
    Question("district", "Did anyone ever say the name of your district?", "region", 0.3, "districts"),
]


class Asker:
    def __init__(self, places: Places):
        self.places = places
        self.towns = np.flatnonzero(places.people >= BIG_TOWN_PEOPLE)
        self.features = np.flatnonzero(places.natural.kind <= 2)

    def next(self, leads: list[int], weights: list[float], skip: set[str]) -> dict | None:
        """The best question not in `skip`, or None when no answer would help."""
        best, best_gain = None, WORTH_ASKING
        for question in QUESTIONS:
            if question.id in skip or len(leads) < 2:
                continue
            groups = getattr(self, f"_{question.id}")(leads)
            gain = question.odds * spread(groups, weights)
            if gain > best_gain:
                best, best_gain, count = question, gain, len(set(groups) - {None})
        if best is None:
            return None
        why = f"The leading places have {count} different {best.splits}." if count > 1 else \
            f"The leading places do not all share the same {best.splits}."
        return {"id": best.id, "text": best.text, "answer_kind": best.answer_kind, "why": why}

    # Each method below puts the leading places into groups. None means that we do not know, or that there is none.

    def _label(self, leads: list[int], part: slice) -> list:
        # The sources spell the same state in different ways, so compare the normalised names.
        names = [tuple(normalise(text) for text in self.places.labels[self.places.label[place]][part]) for place in leads]
        return [name if all(name) else None for name in names]

    def _state(self, leads: list[int]) -> list:
        return self._label(leads, slice(2, 3))

    def _district(self, leads: list[int]) -> list:
        return self._label(leads, slice(1, 3))

    def _town(self, leads: list[int]) -> list:
        lat, lon = self.places.lat, self.places.lon
        return [None if np.isnan(lat[place]) else
                int(np.argmin(distance_km(lat[place], lon[place], lat[self.towns], lon[self.towns]))) for place in leads]

    def _water(self, leads: list[int]) -> list:
        natural, groups = self.places.natural, []
        for place in leads:
            away = distance_km(self.places.lat[place], self.places.lon[place], natural.lat[self.features],
                               natural.lon[self.features])
            best = int(np.argmin(np.nan_to_num(away, nan=np.inf)))
            groups.append(int(natural.name[self.features[best]]) if away[best] <= FEATURE_KM else None)
        return groups

    def _train(self, leads: list[int]) -> list:
        centres: list[int] = []
        groups = []
        for place in leads:
            if np.isnan(self.places.lat[place]):
                groups.append(None)
                continue
            for number, centre in enumerate(centres):
                if distance_km(self.places.lat[place], self.places.lon[place], self.places.lat[centre],
                               self.places.lon[centre]) <= TRAIN_KM:
                    groups.append(number)
                    break
            else:
                centres.append(place)
                groups.append(len(centres) - 1)
        return groups


def spread(groups: list, weights: list[float]) -> float:
    """How evenly the weight is split between the groups: 0 if all in one, higher with more groups."""
    totals: dict = defaultdict(float)
    for group, weight in zip(groups, weights):
        totals[group] += weight
    share = np.array(list(totals.values())) / max(sum(totals.values()), 1e-300)
    share = share[share > 0]
    return float(-(share * np.log(share)).sum())
