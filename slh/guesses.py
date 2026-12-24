"""Find where a guess such as "Akampur, Unnao, Uttar Pradesh" is, looking only inside the named district."""

from dataclasses import dataclass

import numpy as np

from slh.places import SUB_DISTRICT, Places, Region
from slh.sound import SoundModel
from slh.text import normalise


@dataclass(frozen=True)
class Spot:
    lat: float
    lon: float
    place: int | None  # None means the centre of the district


class Locator:
    def __init__(self, places: Places, model: SoundModel, known_name: float):
        self.places, self.model, self.known_name = places, model, known_name
        self._district = np.array([normalise(row[1]) for row in places.labels])
        self._state = np.array([normalise(row[2]) for row in places.labels])

    def regions(self, name: str, kind: str) -> list[Region]:
        """States or districts with this name, or with the closest-sounding one if it is close enough."""
        wanted = normalise(name)
        if not wanted:
            return []
        pool = [region for region in self.places.regions if region.kind == kind]
        exact = [region for region in pool if wanted in region.names]
        if exact:
            return exact
        away = [min(self.model.between(wanted, normalise(region.name)), 99.0) for region in pool]
        nearest = min(away)
        return [region for region, distance in zip(pool, away) if distance <= min(nearest + 0.01, self.known_name)]

    def same_region(self, one: str, other: str, kind: str) -> bool:
        if normalise(one) == normalise(other):
            return bool(normalise(one))
        first = {region.name for region in self.regions(one, kind)}
        return bool(first & {region.name for region in self.regions(other, kind)})

    def find(self, place: str, district: str, state: str) -> Spot | None:
        districts = self.regions(district, "district")
        states = {name for region in self.regions(state, "state") for name in region.names}
        names = {name for region in districts for name in region.names}
        inside = np.isin(self._district, list(names))
        if states and np.any(inside & np.isin(self._state, list(states))):
            inside &= np.isin(self._state, list(states))
        there = np.flatnonzero(inside[self.places.label] & (self.places.known <= SUB_DISTRICT))
        if not len(there):
            return None
        wanted = normalise(place)
        if wanted:
            rows = self.places.name[there]
            away = self.model.distance(wanted, self.places.letters[rows], self.places.lengths[rows])
            best = there[np.lexsort((self.places.known[there], away))[0]]
            if away.min() <= self.known_name:
                return Spot(float(self.places.lat[best]), float(self.places.lon[best]), int(best))
        return Spot(float(np.median(self.places.lat[there])), float(np.median(self.places.lon[there])), None)
