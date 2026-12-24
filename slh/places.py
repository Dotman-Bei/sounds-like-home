"""Every station, town and village in one set of arrays. Stations come first."""

from collections import defaultdict
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np

from slh.blob import Strings, unpack_json
from slh.text import WIDTH, normalise

DATA = Path(__file__).resolve().parent.parent / "data" / "processed"
SOURCES = ["Indian Railways stations", "GeoNames", "OpenStreetMap", "Local Government Directory"]
STATION, GEONAMES, OSM, OFFICIAL = range(4)
EXACT, SUB_DISTRICT, DISTRICT, UNKNOWN = range(4)  # how well a place's position is known


@dataclass(frozen=True)
class Region:
    name: str
    kind: str  # "state" or "district"
    names: tuple[str, ...]  # normalised spellings
    labels: frozenset[int]  # labels of the places inside it, from every source


@dataclass(frozen=True)
class Natural:
    display: Strings
    name: np.ndarray
    lat: np.ndarray
    lon: np.ndarray
    kind: np.ndarray
    kinds: list[str]


@dataclass(frozen=True)
class Routes:
    station: np.ndarray  # station number at each stop
    hours: np.ndarray  # hours since the train's first stop
    offset: np.ndarray  # where each train starts in the two arrays above
    trains: Strings
    median_kmh: float

    @cached_property
    def train(self) -> np.ndarray:
        return np.repeat(np.arange(len(self.offset) - 1, dtype=np.int32), np.diff(self.offset))


@dataclass(frozen=True)
class Places:
    letters: np.ndarray  # one row per distinct name, as letter numbers
    lengths: np.ndarray
    name: np.ndarray  # which distinct name each place has
    lat: np.ndarray
    lon: np.ndarray
    known: np.ndarray  # EXACT, SUB_DISTRICT, DISTRICT or UNKNOWN
    source: np.ndarray
    label: np.ndarray
    labels: list[list[str]]  # [sub-district, district, state]
    people: np.ndarray
    station: np.ndarray  # nearest station
    alias_place: np.ndarray
    alias_name: np.ndarray
    codes: Strings
    displays: tuple[Strings, ...]
    starts: np.ndarray  # first place number of each source
    regions: list[Region]
    natural: Natural
    routes: Routes
    primary_names: np.ndarray  # distinct names used by at least one GeoNames place

    def __len__(self) -> int:
        return len(self.name)

    @property
    def station_count(self) -> int:
        return int(self.starts[1])

    def display(self, place: int) -> str:
        source = int(self.source[place])
        return self.displays[source][place - int(self.starts[source])]

    def spelling(self, name: int) -> str:
        return bytes(self.letters[name, : self.lengths[name]] + 96).decode("ascii")


def _letters(blob: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ends = np.flatnonzero(blob == 10)
    lengths = np.diff(ends, prepend=-1) - 1
    matrix = np.zeros((len(ends), WIDTH), np.uint8)
    matrix[np.arange(WIDTH)[None, :] < lengths[:, None]] = blob[blob != 10] - 96
    return matrix, lengths.astype(np.uint8)


def join_regions(found: list[dict], rows: list[list[str]], first: int) -> list[Region]:
    """States and districts with the labels that every source uses for them.

    GeoNames lists its own labels, which start at row `first`. The other sources spell the same names in their own
    way, so their labels are matched by normalised name: first by main name, then by the other spellings. A district
    must also be in the same state.
    """
    plain = {text: normalise(text) for text in {text for row in rows for text in row[1:]}}
    states, main, other = {}, defaultdict(list), defaultdict(list)
    for number, item in enumerate(found):
        if item["kind"] == "state":
            states |= {spelling: number for spelling in item["names"] if spelling not in states}
    states |= {normalise(item["name"]): number for number, item in enumerate(found) if item["kind"] == "state"}
    for number, item in enumerate(found):
        if item["kind"] == "district":
            state = states.get(plain[rows[first + item["labels"][0]][2]])
            main[state, normalise(item["name"])].append(number)
            for spelling in item["names"]:
                other[state, spelling].append(number)
    inside = [{first + label for label in item["labels"]} for item in found]
    for label, (_, district, name) in enumerate(rows):
        state = states.get(plain[name])
        if state is not None:
            inside[state].add(label)
            for number in main.get((state, plain[district])) or other.get((state, plain[district]), []):
                inside[number].add(label)
    return [Region(item["name"], item["kind"], tuple(item["names"]), frozenset(labels))
            for item, labels in zip(found, inside)]


def load(folder: Path = DATA) -> Places:
    files = {}
    for stem in ("stations", "geonames", "osm", "lgd", "natural", "routes"):
        with np.load(folder / f"{stem}.npz") as archive:
            files[stem] = {key: archive[key] for key in archive.files}
    stations, towns, osm, official = (files[stem] for stem in ("stations", "geonames", "osm", "lgd"))

    # Number the distinct names across all files.
    packed = [_letters(files[stem]["names"]) for stem in ("stations", "geonames", "osm", "lgd", "natural")]
    letters = np.concatenate([matrix for matrix, _ in packed])
    lengths = np.concatenate([size for _, size in packed])
    keys = np.ascontiguousarray(letters).view(f"V{WIDTH}").ravel()
    _, first, number = np.unique(keys, return_index=True, return_inverse=True)
    breaks = np.cumsum([0] + [len(size) for _, size in packed])
    to_shared = [number[breaks[i] : breaks[i + 1]].astype(np.int32) for i in range(5)]

    rows, label = [], []
    for source in (stations, towns, osm, official):
        label.append(source["label"].astype(np.int32) + len(rows))
        rows += unpack_json(source["labels"])
    regions = join_regions(unpack_json(towns["regions"]), rows, first=len(unpack_json(stations["labels"])))

    area = official["label"]
    count = [len(part["name"]) for part in (stations, towns, osm, official)]
    starts = np.cumsum([0] + count)
    exact = np.zeros(sum(count[:3]), np.uint8)
    natural = files["natural"]
    routes = files["routes"]
    return Places(
        letters=letters[first],
        lengths=lengths[first],
        name=np.concatenate([to_shared[i][part["name"]] for i, part in
                             enumerate((stations, towns, osm, official))]),
        lat=np.concatenate([stations["lat"], towns["lat"], osm["lat"], osm["lgd_position"][area, 0]]),
        lon=np.concatenate([stations["lon"], towns["lon"], osm["lon"], osm["lgd_position"][area, 1]]),
        known=np.concatenate([exact, osm["lgd_quality"][area]]),
        source=np.repeat(np.arange(4, dtype=np.uint8), count),
        label=np.concatenate(label),
        labels=rows,
        people=np.concatenate([np.zeros(count[0], np.uint32), towns["pop"], np.zeros(count[2] + count[3], np.uint32)]),
        station=np.concatenate([np.arange(count[0], dtype=np.uint16), towns["station"], osm["station"],
                                osm["lgd_station"][area]]),
        alias_place=towns["alias_place"] + starts[1].astype(np.int32),
        alias_name=to_shared[1][towns["alias_name"]],
        codes=Strings(stations["code"]),
        displays=tuple(Strings(part["display"]) for part in (stations, towns, osm, official)),
        starts=starts,
        regions=regions,
        natural=Natural(Strings(natural["display"]), to_shared[4][natural["name"]], natural["lat"], natural["lon"],
                        natural["kind"], unpack_json(natural["kinds"])),
        routes=Routes(routes["station"], routes["hours"], routes["offset"], Strings(routes["trains"]),
                      float(routes["median_kmh"])),
        primary_names=np.unique(to_shared[1][towns["name"]]),
    )
