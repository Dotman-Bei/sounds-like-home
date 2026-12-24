"""Load the published cases. The files are committed before any case is run."""

import json
from dataclasses import dataclass
from pathlib import Path

from slh.clues import Clue

FOLDER = Path(__file__).resolve().parent / "cases"
SETS = ("tuning", "new", "lion")


@dataclass(frozen=True)
class Home:
    name: str
    also: tuple[str, ...]
    sub_district: str | None
    district: str
    state: str
    lat: float
    lon: float
    position: str


@dataclass(frozen=True)
class Case:
    id: str
    title: str
    clues: tuple[Clue, ...]
    home: Home
    raw: dict  # the case as written in the file, for the results page


def read(item: dict) -> Case:
    clues = tuple(Clue(f"c{number}", clue["kind"], tuple(clue.get("names", ())), clue.get("hours"), clue.get("text", ""))
                  for number, clue in enumerate(item["clues"], 1))
    home = {key: item["home"][key] for key in Home.__dataclass_fields__}
    return Case(item["id"], item["title"], clues, Home(**{**home, "also": tuple(home["also"])}), item)


def load(name: str) -> list[Case]:
    if name not in SETS:
        raise ValueError(f"no such set of cases: {name}")
    body = json.loads((FOLDER / f"{name}.json").read_text(encoding="utf-8"))
    return [read(item) for item in body["cases"]]
