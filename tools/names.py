"""Helpers shared by the scripts that build the processed data."""

import json
from functools import cache
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from slh.blob import pack
from slh.geo import unit_vectors
from slh.text import normalise

RAW = Path("data/raw")
OUT = Path("data/processed")


class NameTable:
    """Distinct normalised names, numbered in the order they first appear."""

    def __init__(self) -> None:
        self._ids: dict[str, int] = {}

    def add(self, name: str) -> int:
        return self._ids.setdefault(normalise(name), len(self._ids))

    def __len__(self) -> int:
        return len(self._ids)

    def packed(self) -> np.ndarray:
        return pack(list(self._ids))


class LabelTable:
    """Distinct [sub-district, district, state] labels."""

    def __init__(self) -> None:
        self._ids: dict[tuple[str, str, str], int] = {}

    def add(self, sub: str, district: str, state: str) -> int:
        return self._ids.setdefault((tidy(sub), tidy(district), tidy(state)), len(self._ids))

    def rows(self) -> list[list[str]]:
        return [list(key) for key in self._ids]


def tidy(name: str) -> str:
    """Give names written in capitals ordinary capital letters."""
    name = " ".join((name or "").split())
    return name.title().replace(" And ", " and ") if name.isupper() else name


@cache
def located_stations() -> list[tuple[str, str, float, float]]:
    """Every station that has a position, as (code, name, latitude, longitude), in file order."""
    features = json.loads((RAW / "stations.json").read_text(encoding="utf-8"))["features"]
    return [(f["properties"]["code"], f["properties"]["name"], f["geometry"]["coordinates"][1],
             f["geometry"]["coordinates"][0]) for f in features if f.get("geometry")]


def nearest_station(lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    """The number of the nearest station to each point."""
    points = np.array([station[2:] for station in located_stations()])
    return cKDTree(unit_vectors(points[:, 0], points[:, 1])).query(unit_vectors(lat, lon))[1].astype(np.uint16)


def save(stem: str, /, **arrays: np.ndarray) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{stem}.npz"
    np.savez_compressed(path, **arrays)
    print(f"{path.name}: {path.stat().st_size / 1e6:.1f} MB", flush=True)
