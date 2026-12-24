"""How well every place fits each clue, from 0 to 1. No clue can rule a place out."""

from dataclasses import dataclass, field

import numpy as np

from slh.clues import Clue
from slh.geo import distance_km
from slh.grid import Grid
from slh.guesses import Locator
from slh.places import EXACT, STATION, SUB_DISTRICT, Places, Region
from slh.search import NameIndex
from slh.settings import Settings
from slh.sound import SoundModel
from slh.text import normalise

FINE, COARSE = Grid(0.02), Grid(0.1)  # about 2 km and 11 km
ANCHORS = 3000  # strongest matches kept for a "near" clue
VILLAGE_BLUR_KM = 11.0  # 90% of a typical sub-district's places lie within this of its centre
CITY_PEOPLE = 20_000
CITY_KM = 25.0
WIDE_KM = 50.0  # beyond this reach the coarse grid is exact enough, and much faster
FARTHEST_KM = 150.0  # a place further away than this is not "near", whatever time was remembered
REGION_WORDS = ("district", "zilla", "zila", "jila", "state")


@dataclass
class Fit:
    clue: Clue
    value: np.ndarray  # fit of each place, 0 to 1
    unknown: np.ndarray | None = None  # places whose position is not known well enough to judge
    detail: dict = field(default_factory=dict)  # what the evidence text needs


class Unscored(Exception):
    """The clue cannot be used. The message says why, in words for the user."""


class Scorer:
    def __init__(self, places: Places, model: SoundModel, settings: Settings):
        self.places, self.settings = places, settings
        self.index = NameIndex(places.letters, places.lengths, model)
        self.model = model
        self._fine = FINE.cells(places.lat, places.lon)
        self._coarse = COARSE.cells(places.lat, places.lon)
        towns = np.flatnonzero(places.people >= CITY_PEOPLE)
        other = np.isin(places.alias_place, towns)
        self._city_place = np.concatenate([towns, places.alias_place[other]])
        self._city_name = np.concatenate([places.name[towns], places.alias_name[other]])
        self.locator = Locator(places, model, settings.known_name)

    def fit(self, clue: Clue, count: int) -> Fit:
        """Score the first `count` places. Stations come first, so a smaller count means stations only."""
        if clue.kind == "other":
            raise Unscored("Kept as a note. The ranking does not use this kind of clue.")
        heard = [name for name in (normalise(name) for name in clue.names) if name]
        if not heard:
            raise Unscored("There are no letters here that we can match.")
        return getattr(self, f"_{clue.kind}")(clue, heard, count)

    def _sound(self, heard: list[str]) -> np.ndarray:
        """Fit of every distinct name to the closest remembered version."""
        fit = np.zeros(len(self.places.lengths), np.float32)
        for version in heard:
            names, distance = self.index.search(version, self.settings.candidates)
            fit[names] = np.maximum(fit[names], np.exp(-self.settings.name_decay * distance))
        return fit

    def _name(self, clue: Clue, heard: list[str], count: int) -> Fit:
        by_name = self._sound(heard)
        value = by_name[self.places.name[:count]]
        if count > self.places.station_count:
            np.maximum.at(value, self.places.alias_place, by_name[self.places.alias_name])
        return Fit(clue, value, detail={"by_name": by_name})

    def _near(self, clue: Clue, heard: list[str], count: int) -> Fit:
        places, natural = self.places, self.places.natural
        by_name = self._sound(heard)
        value = by_name[places.name]
        np.maximum.at(value, places.alias_place, by_name[places.alias_name])
        strong = np.flatnonzero((value > 0.001) & (places.known <= SUB_DISTRICT))
        features = np.flatnonzero(by_name[natural.name] > 0.001)
        weight = np.concatenate([value[strong], by_name[natural.name[features]]])
        lat = np.concatenate([places.lat[strong], natural.lat[features]])
        lon = np.concatenate([places.lon[strong], natural.lon[features]])
        exact = np.concatenate([places.known[strong] == EXACT, np.ones(len(features), bool)])
        which = np.concatenate([strong, -1 - features])  # below zero means a natural feature
        best = np.argsort(-weight, kind="stable")[:ANCHORS]
        weight, lat, lon, exact, which = (part[best] for part in (weight, lat, lon, exact, which))
        if not len(weight):
            raise Unscored("No place we know sounds like this.")

        reach = min(clue.hours * places.routes.median_kmh, FARTHEST_KM) if clue.hours else self.settings.near_km
        blurred = float(np.hypot(reach, VILLAGE_BLUR_KM))
        grid, (row, column) = (COARSE, self._coarse) if reach > WIDE_KM else (FINE, self._fine)
        sharp = grid.spread(lat[exact], lon[exact], weight[exact], reach)
        np.maximum(sharp, grid.spread(lat[~exact], lon[~exact], weight[~exact], blurred), out=sharp)
        row, column = row[:count], column[:count]
        fit = sharp[row, column]
        unknown = None
        if count > places.station_count:
            rough = places.known[:count] == SUB_DISTRICT
            fit[rough] = grid.spread(lat, lon, weight, blurred)[row[rough], column[rough]]
            unknown = places.known[:count] > SUB_DISTRICT
        return Fit(clue, fit, unknown, {"weight": weight, "lat": lat, "lon": lon, "which": which, "reach": reach})

    def city(self, heard: list[str]) -> int:
        """The largest of the towns whose name sounds closest."""
        letters, lengths = self.places.letters[self._city_name], self.places.lengths[self._city_name]
        distance = np.min([self.model.distance(version, letters, lengths) for version in heard], axis=0)
        if distance.min() > self.settings.known_name:
            raise Unscored("We do not know a city with this name.")
        close = self._city_place[distance <= distance.min() + 0.01]
        return int(close[np.argmax(self.places.people[close])])

    def _travel(self, clue: Clue, heard: list[str], count: int) -> Fit:
        places, routes = self.places, self.places.routes
        city = self.city(heard)
        stations = slice(0, places.station_count)
        away = distance_km(places.lat[city], places.lon[city], places.lat[stations], places.lon[stations])
        in_city = away <= CITY_KM
        if not in_city.any():
            raise Unscored("There is no railway station near this city in our data.")

        # For each train that calls at the city, the hours between the city and every other stop.
        at_city = in_city[routes.station]
        trains = np.unique(routes.train[at_city])
        chosen = np.isin(routes.train, trains)
        train, station, hours = routes.train[chosen], routes.station[chosen], routes.hours[chosen]
        gap = np.full(len(hours), np.inf, np.float32)
        for stop in np.flatnonzero(at_city):
            start, end = np.searchsorted(train, [routes.train[stop], routes.train[stop] + 1])
            gap[start:end] = np.minimum(gap[start:end], np.abs(hours[start:end] - routes.hours[stop]))
        moving = gap > 0.05
        fit = np.exp(-0.5 * (np.log(np.maximum(gap, 0.05) / clue.hours) / self.settings.travel_spread) ** 2)
        total = np.bincount(station, fit, places.station_count)
        served = np.bincount(station, minlength=places.station_count)
        speed = float(np.median(away[station[moving]] / gap[moving])) if moving.any() else routes.median_kmh
        guess = np.maximum(away, 1.0) / max(speed, 1.0)
        by_station = np.exp(-0.5 * (np.log(guess / clue.hours) / self.settings.travel_spread) ** 2)
        by_station = np.where(served > 0, total / np.maximum(served, 1), by_station).astype(np.float32)
        unknown = places.known[:count] > SUB_DISTRICT if count > places.station_count else None
        return Fit(clue, by_station[places.station[:count]], unknown,
                   {"city": city, "guess": guess, "train": train, "station": station, "gap": gap})

    def regions(self, heard: list[str]) -> list[Region]:
        spellings = [(self._region_word(version), region, name) for version in heard
                     for region in self.places.regions for name in region.names]
        exact = [region for version, region, name in spellings if version == name]
        if exact:
            return list({id(region): region for region in exact}.values())
        scored = [(self.model.between(self._region_word(version), normalise(region.name)), region)
                  for version in heard for region in self.places.regions]
        nearest = min(distance for distance, _ in scored)
        if nearest > self.settings.known_name:
            return []
        return [region for distance, region in scored if distance <= nearest + 0.01]

    def _guess(self, clue: Clue, heard: list[str], count: int) -> Fit:
        spots = []
        for guess in clue.names:
            parts = [part.strip() for part in guess.split(",")]
            spot = self.locator.find(*parts) if len(parts) == 3 else None
            if spot:
                spots.append((guess, spot))
        if not spots:
            raise Unscored("We could not find the guessed places on our map.")
        lat, lon = np.array([spot.lat for _, spot in spots]), np.array([spot.lon for _, spot in spots])
        pull = FINE.spread(lat, lon, np.ones(len(spots)), self.settings.near_km)
        value = pull[self._fine[0][:count], self._fine[1][:count]]
        unknown = self.places.known[:count] > SUB_DISTRICT if count > self.places.station_count else None
        return Fit(clue, value, unknown, {"lat": lat, "lon": lon, "guesses": [guess for guess, _ in spots]})

    @staticmethod
    def _region_word(version: str) -> str:
        for word in REGION_WORDS:
            if version.endswith(word) and len(version) > len(word) + 2:
                return version[: -len(word)]
        return version

    def _region(self, clue: Clue, heard: list[str], count: int) -> Fit:
        places = self.places
        found = self.regions(heard)
        if not found:
            fit = self._near(clue, heard, count)
            fit.detail["as_near"] = True
            return fit
        named = np.zeros(len(places.labels), bool)
        named[list(set().union(*(region.labels for region in found)))] = True
        inside = named[places.label]
        exact = inside & (places.known == EXACT)
        lat, lon = places.lat[exact], places.lon[exact]
        pull = COARSE.spread(lat, lon, np.ones(len(lat), np.float32), self.settings.region_fall_km)
        value = pull[self._coarse[0][:count], self._coarse[1][:count]]
        value[inside[:count]] = 1.0
        # The district of an official village is known even when its position is not.
        unknown = (places.known > SUB_DISTRICT) & ~inside if count > places.station_count else None
        return Fit(clue, value, unknown, {"regions": found, "lat": lat, "lon": lon})


def contribution(fit: Fit, wrong: float) -> np.ndarray:
    """What a clue adds to each place's score.

    If the clue is wrong, it says nothing about where home is, so every place gets the same small amount:
    the chance of a wrong clue times the average fit. That amount is the most a clue can take away.
    """
    known = slice(None) if fit.unknown is None else ~fit.unknown
    average = max(float(np.mean(fit.value[known], dtype=np.float64)), 1e-9)
    added = np.log((1 - wrong) * fit.value + wrong * average)
    if fit.unknown is not None:
        added[fit.unknown] = np.log(average)  # neutral: neither helped nor harmed
    return added
