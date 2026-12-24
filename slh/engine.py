"""The whole ranking behind one call: clues in, shortlist out."""

from dataclasses import asdict

import numpy as np

from slh import places as place_data
from slh.clues import Clue
from slh.evidence import Explainer
from slh.places import Places
from slh.questions import Asker
from slh.score import Scorer
from slh.settings import SOUND, Settings
from slh.shortlist import Line, Ranking, Shortlister
from slh.sound import SoundModel

LINES = 10
FOLDED_SHOWN = 12
POSITIONS = ["exact", "sub-district", "district", "unknown"]


class Engine:
    def __init__(self, places: Places, model: SoundModel, settings: Settings):
        self.places, self.settings = places, settings
        self.scorer = Scorer(places, model, settings)
        self.shortlister = Shortlister(self.scorer)
        self.explainer = Explainer(self.scorer)
        self.asker = Asker(places)

    @classmethod
    def load(cls) -> "Engine":
        return cls(place_data.load(), SoundModel.load(SOUND), Settings.load())

    def count(self, scope: str) -> int:
        return self.places.station_count if scope == "stations" else len(self.places)

    def rank(self, clues: list[Clue], scope: str) -> Ranking:
        return self.shortlister.rank(clues, self.count(scope))

    def shortlist(self, clues: list[Clue], scope: str = "places", asked: set[str] = frozenset()) -> dict:
        """What the app shows. `asked` holds the ids of questions that were already put to the person."""
        ranking = self.rank(clues, scope)
        lines = self.shortlister.lines(ranking, LINES) if ranking.fits else []
        shares = [ranking.share(line.lead) for line in lines]
        answer = {
            "scope": scope,
            "searched": ranking.count,
            "lines": [self._line(ranking, line, share) for line, share in zip(lines, shares)],
            "used": [fit.clue.id for fit in ranking.fits],
            "unused": [{"clue_id": clue.id, "reason": reason} for clue, reason in ranking.unused],
            "too_little": self._too_little(ranking, shares),
            "next_question": self.asker.next([line.lead for line in lines], shares,
                                             set(asked) | self._known(ranking)),
        }
        if scope == "stations" and ranking.fits:
            weight = np.exp(ranking.score.astype(np.float64) - ranking.top)
            answer["weights"] = [float(f"{value:.6g}") for value in weight / ranking.total]
        return answer

    def _too_little(self, ranking: Ranking, shares: list[float]) -> str | None:
        if not ranking.fits:
            return "Add a clue to start."
        if len(ranking.fits) == 1:
            return "There is only one clue that the ranking can use. Add another."
        if sum(shares) < self.settings.enough_share:
            return "These clues fit too many places. Add another."
        return None

    def _known(self, ranking: Ranking) -> set[str]:
        """Questions that the clues have already answered."""
        known = {"train"} if any(fit.clue.kind == "travel" for fit in ranking.fits) else set()
        for fit in ranking.fits:
            known |= {region.kind for region in fit.detail.get("regions", [])}
        if "district" in known:
            known.add("state")
        return known

    def _line(self, ranking: Ranking, line: Line, share: float) -> dict:
        return {
            "place": self.describe(line.lead),
            "share": round(share, 5),
            "evidence": self._evidence(ranking, line.lead),
            "folded": [{"place": self.describe(place), "evidence": self._evidence(ranking, place)}
                       for place in line.members[:FOLDED_SHOWN]],
            "folded_count": len(line.members),
        }

    def _evidence(self, ranking: Ranking, place: int) -> list[dict]:
        return [asdict(self.explainer.explain(fit, place)) for fit in ranking.fits]

    def describe(self, place: int) -> dict:
        places = self.places
        sub, district, state = places.labels[places.label[place]]
        lat, lon = float(places.lat[place]), float(places.lon[place])
        return {
            "id": place,
            "name": places.display(place),
            "sub_district": sub or None,
            "district": district or None,
            "state": state or None,
            "lat": None if np.isnan(lat) else round(lat, 4),
            "lon": None if np.isnan(lon) else round(lon, 4),
            "position": POSITIONS[int(places.known[place])],
            "source": place_data.SOURCES[int(places.source[place])],
            "station_code": places.codes[place] if place < places.station_count else None,
        }
