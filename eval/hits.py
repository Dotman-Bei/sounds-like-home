"""What counts as finding the right place."""

import numpy as np

from eval.cases import Home
from slh.geo import distance_km
from slh.guesses import Locator
from slh.places import SUB_DISTRICT, Places
from slh.text import normalise

HIT_KM = 30.0
RULE = ("A suggested place is a hit when it is within 30 km of the confirmed place, or inside its reported "
        "sub-district. A line that holds several places is judged by its first place only.")
AI_RULE = ("The AI model's guess is also a hit when its name, allowing for spelling, and its district match the "
           "confirmed place, even if our map does not have it.")


def in_sub_district(row: list[str], home: Home) -> bool:
    """Whether a label [sub-district, district, state] is the home's reported sub-district."""
    return bool(home.sub_district) and [normalise(part) for part in row] == [
        normalise(part) for part in (home.sub_district, home.district, home.state)]


def hit_places(places: Places, home: Home) -> np.ndarray:
    """The numbers of all places that would count as a hit."""
    away = distance_km(home.lat, home.lon, places.lat, places.lon)
    close = (np.nan_to_num(away, nan=np.inf) <= HIT_KM) & (places.known <= SUB_DISTRICT)
    if home.sub_district:
        close |= np.array([in_sub_district(row, home) for row in places.labels])[places.label]
    return np.flatnonzero(close)


def guess_hits(locator: Locator, guess: dict, home: Home) -> bool:
    """Judge one AI guess, {"place", "district", "state"}, by the same rule as a place in our ranking."""
    same_district = locator.same_region(guess["district"], home.district, "district")
    if same_district:
        names = [normalise(name) for name in (home.name, *home.also)]
        said = normalise(guess["place"])
        if said and min(locator.model.between(said, name) for name in names) <= SPELLING:
            return True
    spot = locator.find(guess["place"], guess["district"], guess["state"])
    if spot is None:
        return False
    if distance_km(home.lat, home.lon, spot.lat, spot.lon) <= HIT_KM:
        return True
    return spot.place is not None and in_sub_district(locator.places.labels[locator.places.label[spot.place]], home)


SPELLING = 6.0  # sound distance still treated as the same name: about one or two small changes
