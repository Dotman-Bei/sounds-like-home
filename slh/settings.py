"""The fixed settings. They are chosen before any new case is run, then locked."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "settings"
SOUND = FOLDER / "sound.json"
RANKING = FOLDER / "ranking.json"


@dataclass(frozen=True)
class Settings:
    candidates: int = 5000  # names scored by the sound model for each remembered name
    name_decay: float = 0.7  # how fast a name's fit falls as it sounds more different
    wrong_name: float = 0.1  # chance that each kind of clue is simply wrong
    wrong_near: float = 0.2
    wrong_travel: float = 0.2
    wrong_region: float = 0.3
    wrong_guess: float = 0.5  # an AI model's own guess, used only as a weak extra clue
    near_km: float = 15.0  # what "near" means when no travel time is given
    travel_spread: float = 0.7  # a remembered time is often out by a factor of two (log scale)
    region_fall_km: float = 40.0  # how fast a region's fit falls outside its border
    known_name: float = 8.0  # a region or city counts as recognised below this sound distance
    fold_km: float = 10.0  # places fold together only when this close
    fold_sound: float = 6.0  # and this similar in name
    enough_share: float = 0.1  # below this, the ten lines together are "too little to go on"

    def wrong(self, kind: str) -> float:
        return float(getattr(self, f"wrong_{kind}"))

    def save(self, path: Path = RANKING) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=1) + "\n", encoding="utf-8", newline="\n")

    @classmethod
    def load(cls, path: Path = RANKING) -> "Settings":
        return cls(**json.loads(path.read_text(encoding="utf-8")))
