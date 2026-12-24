"""Build osm.npz from two OpenStreetMap downloads. © OpenStreetMap contributors, ODbL.

Everything worked out from OpenStreetMap stays in this one file, including the sub-district centres
that give official villages an approximate position.
"""

import csv
import difflib
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from slh.blob import pack, pack_json, unpack_json
from slh.geo import unit_vectors
from slh.text import normalise
from tools.names import OUT, RAW, LabelTable, NameTable, nearest_station, save

LOCALITIES = Path("data/sources/osm-localities/localities.tsv")
SUB_DISTRICT, DISTRICT, NOWHERE = 1, 2, 3


def first_point(coordinates: list) -> list[float]:
    while isinstance(coordinates[0], list):
        coordinates = coordinates[0]
    return coordinates


def features():
    with zipfile.ZipFile(RAW / "osm_populated_places.zip").open("populated_places.geojson") as raw:
        for line in io.TextIOWrapper(raw, encoding="utf-8"):
            if line.startswith('{ "type": "Feature"'):
                feature = json.loads(line.rstrip().rstrip(","))
                yield feature["properties"], first_point(feature["geometry"]["coordinates"])


def close(name: str, choices, cutoff: float = 0.75) -> str | None:
    return (difflib.get_close_matches(name, list(choices), 1, cutoff) or [None])[0]


def centre(points: list[tuple[float, float]]) -> tuple[float, float]:
    return tuple(np.median(np.array(points), axis=0))


def village_centres(wanted: list[list[str]], areas: dict) -> tuple[np.ndarray, np.ndarray]:
    """Give each official sub-district a position: its own centre, else its district's, else none."""
    by_state, by_district = defaultdict(lambda: defaultdict(dict)), defaultdict(list)
    for (state, district, sub), points in areas.items():
        by_state[state][district][sub] = points
        by_district[(state, district)] += points
    position = np.full((len(wanted), 2), np.nan, np.float32)
    quality = np.full(len(wanted), NOWHERE, np.uint8)
    for index, row in enumerate(wanted):
        sub, district, state = (normalise(part) for part in row)
        state = state if state in by_state else close(state, by_state, 0.6)
        if state is None:
            continue
        there = by_state[state]
        district_match = district if district in there else close(district, there)
        points = None
        if district_match:
            subs = there[district_match]
            sub_match = sub if sub in subs else close(sub, subs)
            points = subs.get(sub_match)
        if points is None:
            same = [subs[sub] for subs in there.values() if sub in subs]
            points = same[0] if len(same) == 1 else None
        if points is not None:
            position[index], quality[index] = centre(points), SUB_DISTRICT
        elif district_match:
            position[index], quality[index] = centre(by_district[(state, district_match)]), DISTRICT
    return position, quality


def main() -> None:
    names, labels = NameTable(), LabelTable()
    areas: dict[tuple[str, str, str], list] = defaultdict(list)
    display, ids, lat, lon, label = [], [], [], [], []
    all_points, all_labels = [], []
    for about, (x, y, *_) in features():
        area = labels.add(about["adm3_name"], about["adm2_name"], about["adm1_name"])
        all_points.append((y, x))
        all_labels.append(area)
        name = about.get("name_en") or about.get("name_latin") or about.get("name")
        if name and about.get("place"):
            display.append(name), ids.append(names.add(name)), lat.append(y), lon.append(x), label.append(area)
    rows = labels.rows()
    for point, area in zip(all_points, all_labels):
        sub, district, state = rows[area]
        areas[(normalise(state), normalise(district), normalise(sub))].append(point)

    with LOCALITIES.open(encoding="utf-8", newline="") as file:
        local = [row for row in csv.reader(file, delimiter="\t")][1:]
    where = np.array([(float(row[1]), float(row[2])) for row in local])
    known = np.array(all_points)
    near = cKDTree(unit_vectors(known[:, 0], known[:, 1])).query(unit_vectors(where[:, 0], where[:, 1]))[1]
    for row, (y, x), index in zip(local, where, near):
        name = row[4] or row[3]
        display.append(name), ids.append(names.add(name)), lat.append(y), lon.append(x)
        label.append(all_labels[index])

    with np.load(OUT / "lgd.npz") as official:
        wanted = unpack_json(official["labels"])
        used = np.bincount(official["label"], minlength=len(wanted))
    position, quality = village_centres(wanted, areas)
    lat, lon = np.array(lat, np.float32), np.array(lon, np.float32)
    placed = np.nan_to_num(position)
    save("osm", display=pack(display), names=names.packed(), name=np.array(ids, np.int32),
         lat=lat, lon=lon, station=nearest_station(lat, lon), label=np.array(label, np.uint16),
         labels=pack_json(rows), lgd_position=position, lgd_quality=quality,
         lgd_station=nearest_station(placed[:, 0], placed[:, 1]))
    share = [used[quality == level].sum() / used.sum() for level in (SUB_DISTRICT, DISTRICT, NOWHERE)]
    print(f"{len(display):,} named places; official villages placed by sub-district {share[0]:.1%}, "
          f"by district {share[1]:.1%}, not placed {share[2]:.1%}")


if __name__ == "__main__":
    main()
