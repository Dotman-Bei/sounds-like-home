"""A tiny invented place list, so that tests are quick and use no real case."""

import numpy as np

from slh.blob import Strings, pack
from slh.places import Natural, Places, Region, Routes
from slh.settings import Settings
from slh.sound import SYMBOLS, SoundModel
from slh.text import encode, normalise

LABELS = [["", "Eastdist", "Upland"], ["", "Westdist", "Upland"], ["", "Southdist", "Lowland"]]
# name, latitude, longitude, label, people. Stations first.
STATIONS = [("Tamsol Jn", 25.00, 80.00, 0, "TML"), ("Birpat", 25.00, 81.00, 0, "BPT"),
            ("Kolvihar", 25.00, 84.00, 1, "KVR"), ("Dunmara", 20.00, 78.00, 2, "DMR")]
TOWNS = [("Tamsol", 25.01, 80.01, 0, 90_000), ("Birpat", 25.01, 81.01, 0, 5_000),
         ("Kolvihar", 25.02, 84.02, 1, 900_000), ("Dunmara", 20.01, 78.01, 2, 60_000),
         ("Neelgaon", 25.10, 80.10, 0, 0), ("Nilgaon", 25.12, 80.12, 0, 0), ("Nilgaon", 20.10, 78.10, 2, 0),
         ("Oldname", 21.00, 79.00, 2, 0)]
OFFICIAL = [("Neelgaon", 0, 1), ("Neelgaon", 1, 3)]  # name, label, how well its position is known


def model() -> SoundModel:
    swap = np.full((SYMBOLS, SYMBOLS), 5.0, np.float32)
    np.fill_diagonal(swap, 0)
    for one, other in ("ei", "ou", "vw", "bv"):
        i, j = ord(one) - 96, ord(other) - 96
        swap[i, j] = swap[j, i] = 2.0
    gap = np.full(SYMBOLS, 4.0, np.float32)
    gap[[1, 8, 27]] = 2.5  # a, h and doubled letters
    return SoundModel(swap, gap)


def places() -> Places:
    rows = [(n, y, x, lab, 0, 0) for n, y, x, lab, _ in STATIONS]
    rows += [(n, y, x, lab, people, 0) for n, y, x, lab, people in TOWNS]
    centre = {0: (25.0, 80.5), 1: (np.nan, np.nan)}
    rows += [(n, *centre[lab], lab, 0, known) for n, lab, known in OFFICIAL]
    natural = [("Sona Nadi", 25.05, 80.05, 0), ("Kali Hill", 20.05, 78.05, 2)]
    shown = [row[0].removesuffix(" Jn") for row in rows]
    spelt = sorted({normalise(name) for name in shown} | {"newname"} | {normalise(row[0]) for row in natural})
    number = {name: index for index, name in enumerate(spelt)}
    letters, lengths = encode(spelt)
    column = [np.array(values) for values in zip(*rows)]
    starts = np.cumsum([0, len(STATIONS), len(TOWNS), 0, len(OFFICIAL)])
    lat, lon = column[1].astype(np.float32), column[2].astype(np.float32)
    stations_lon = np.array([row[2] for row in STATIONS])
    stations_lat = np.array([row[1] for row in STATIONS])
    near = [int(np.argmin((stations_lat - np.nan_to_num(y, nan=25)) ** 2 + (stations_lon - np.nan_to_num(x, nan=84)) ** 2))
            for y, x in zip(lat, lon)]
    parts = [STATIONS, TOWNS, [], OFFICIAL]
    return Places(
        letters=letters, lengths=lengths, name=np.array([number[normalise(name)] for name in shown], np.int32),
        lat=lat, lon=lon, known=column[5].astype(np.uint8), source=np.repeat(np.arange(4, dtype=np.uint8), np.diff(starts)),
        label=column[3].astype(np.int32), labels=LABELS, people=column[4].astype(np.uint32),
        station=np.array(near, np.uint16), alias_place=np.array([starts[1] + 7]), alias_name=np.array([number["newname"]]),
        codes=Strings(pack([row[4] for row in STATIONS])),
        displays=tuple(Strings(pack([row[0] for row in part])) for part in parts), starts=starts,
        regions=[Region("Upland", "state", ("upland",), frozenset({0, 1})),
                 Region("Lowland", "state", ("lowland",), frozenset({2})),
                 Region("Eastdist", "district", ("eastdist",), frozenset({0})),
                 Region("Westdist", "district", ("westdist",), frozenset({1})),
                 Region("Southdist", "district", ("oldsouth", "southdist"), frozenset({2}))],
        natural=Natural(Strings(pack([row[0] for row in natural])),
                        np.array([number[normalise(row[0])] for row in natural], np.int32),
                        np.array([row[1] for row in natural], np.float32), np.array([row[2] for row in natural], np.float32),
                        np.array([row[3] for row in natural], np.uint8), ["river", "lake", "hill", "natural feature"]),
        # One train: Tamsol, Birpat, Kolvihar, at 0, 2 and 10 hours.
        routes=Routes(np.array([0, 1, 2], np.uint16), np.array([0, 2, 10], np.float32), np.array([0, 3], np.int32),
                      Strings(pack(["101 Upland Mail"])), 40.0),
        primary_names=np.arange(len(spelt)),
    )


SETTINGS = Settings(candidates=1000)


def engine():
    from slh.engine import Engine  # imported here because the first tests are written before the engine exists

    return Engine(places(), model(), SETTINGS)
