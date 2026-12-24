"""Say in plain words how one place fits each clue."""

from dataclasses import dataclass

import numpy as np

from slh.geo import distance_km
from slh.places import EXACT, Places
from slh.score import Fit, Scorer
from slh.text import normalise


CLOSE, FAR = 6.0, 12.0  # sound distances: about one or two small changes, and about three or four


@dataclass(frozen=True)
class Evidence:
    clue_id: str
    support: str  # "for", "weak", "against" or "unknown"
    fit: float
    text: str


def hours_text(hours: float) -> str:
    return f"{hours:.1f}".removesuffix(".0") + (" hour" if round(hours, 1) == 1 else " hours")


def km_text(km: float, rough: bool = False) -> str:
    return "under 1 km" if km < 1 else f"{'about ' if rough else ''}{km:.0f} km"


class Explainer:
    def __init__(self, scorer: Scorer):
        self.scorer, self.places = scorer, scorer.places

    def explain(self, fit: Fit, place: int) -> Evidence:
        value = float(fit.value[place])
        if fit.unknown is not None and fit.unknown[place]:
            return Evidence(fit.clue.id, "unknown", value, "We do not know where this place is, so this clue is not used.")
        kind = "near" if fit.detail.get("as_near") else fit.clue.kind
        strong, some = (0.2, 0.02) if kind in ("travel", "region", "guess") else self._sound_levels(kind)
        support = "for" if value >= strong else "weak" if value >= some else "against"
        return Evidence(fit.clue.id, support, round(value, 3), getattr(self, f"_{kind}")(fit, place, support))

    def _sound_levels(self, kind: str) -> tuple[float, float]:
        """Fits that mean "sounds close" and "sounds a little like". A nearby place may also be a way off."""
        allowed = 0.3 if kind == "near" else 1.0
        return tuple(allowed * float(np.exp(-self.scorer.settings.name_decay * far)) for far in (CLOSE, FAR))

    def _name(self, fit: Fit, place: int, support: str) -> str:
        places = self.places
        spellings = [int(places.name[place])]
        if place >= places.station_count:
            spellings += places.alias_name[places.alias_place == place].tolist()
        by_name = fit.detail["by_name"]
        best = max(spellings, key=lambda name: by_name[name])
        heard = min(fit.clue.names, key=lambda name: self.scorer.model.between(normalise(name), places.spelling(best)))
        shown = f"“{places.display(place)}”"
        if best != spellings[0]:
            shown += f", also written “{places.spelling(best).title()}”,"
        if normalise(heard) == places.spelling(best):
            return f"{shown} matches “{heard}”."
        words = {"for": "sounds close to", "weak": "sounds a little like", "against": "does not sound like"}
        return f"{shown} {words[support]} “{heard}”."

    def _near(self, fit: Fit, place: int, support: str) -> str:
        detail, places = fit.detail, self.places
        away = distance_km(places.lat[place], places.lon[place], detail["lat"], detail["lon"])
        best = int(np.argmax(detail["weight"] * np.exp(-0.5 * (away / detail["reach"]) ** 2)))
        which = int(detail["which"][best])
        said = " or ".join(f"“{name}”" for name in fit.clue.names)
        if support == "against":
            return f"Nothing close by sounds like {said}."
        if which < 0:
            name = f"{places.natural.display[-1 - which]} ({places.natural.kinds[places.natural.kind[-1 - which]]})"
        else:
            name = places.display(which)
        if which == place:
            return f"This place itself sounds like {said}."
        far = km_text(float(away[best]), places.known[place] != EXACT)
        return f"{name} is {far} away and sounds like {said}."

    def _travel(self, fit: Fit, place: int, support: str) -> str:
        detail, places = fit.detail, self.places
        station = int(places.station[place])
        city, said = places.display(detail["city"]), hours_text(fit.clue.hours)
        calls = np.flatnonzero(detail["station"] == station)
        rough = "" if places.known[place] == EXACT else ", by its approximate position"
        start = "" if place == station else f"Nearest station{rough}: {places.display(station)}. "
        if not len(calls):
            guess = hours_text(float(detail["guess"][station]))
            return f"{start}No direct train to {city} in our data; by distance about {guess}. The clue says {said}."
        gap = detail["gap"][calls]
        best = int(np.argmin(np.abs(np.log(np.maximum(gap, 0.05) / fit.clue.hours))))
        train = places.routes.trains[int(detail["train"][calls[best]])]
        others = (f", the closest of {len(calls)} direct trains ({gap.min():.0f} to {hours_text(round(float(gap.max())))})"
                  if len(calls) > 1 else "")
        return f"{start}Train {train} takes about {hours_text(float(gap[best]))} to {city}{others}. The clue says {said}."

    def _region(self, fit: Fit, place: int, support: str) -> str:
        detail, places = fit.detail, self.places
        names = " or ".join(dict.fromkeys(region.name for region in detail["regions"]))
        if any(int(places.label[place]) in region.labels for region in detail["regions"]):
            return f"In {names}."
        away = float(np.min(distance_km(places.lat[place], places.lon[place], detail["lat"], detail["lon"])))
        return f"Outside {names}, {km_text(away, places.known[place] != EXACT)} from the nearest place inside it."

    def _guess(self, fit: Fit, place: int, support: str) -> str:
        detail, places = fit.detail, self.places
        away = distance_km(places.lat[place], places.lon[place], detail["lat"], detail["lon"])
        best = int(np.argmin(away))
        return f"The AI model's guess “{detail['guesses'][best]}” is {km_text(float(away[best]), places.known[place] != EXACT)} away."
