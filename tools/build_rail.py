"""Build stations.npz and routes.npz from datameet/railways (CC0). District labels come from GeoNames."""

import json

import numpy as np
from scipy.spatial import cKDTree

from slh.blob import pack, pack_json, unpack_json
from slh.geo import distance_km, unit_vectors
from tools.names import OUT, RAW, LabelTable, NameTable, located_stations, save, tidy

STATION_WORDS = {"jn", "jn.", "junction", "halt", "h", "cabin", "terminus"}


def match_name(name: str) -> str:
    """Drop words such as "Jn" that describe the station rather than name the place."""
    words = name.split()
    while len(words) > 1 and words[-1].lower() in STATION_WORDS:
        words.pop()
    return " ".join(words)


def spot(lon: float, lat: float) -> tuple[float, float]:
    return round(lon, 5), round(lat, 5)


def main() -> None:
    found = located_stations()
    lat = np.array([station[2] for station in found], np.float32)
    lon = np.array([station[3] for station in found], np.float32)

    with np.load(OUT / "geonames.npz") as towns:
        near = cKDTree(unit_vectors(towns["lat"], towns["lon"])).query(unit_vectors(lat, lon))[1]
        rows = unpack_json(towns["labels"])
        town_label = towns["label"][near]
    names, labels = NameTable(), LabelTable()
    ids = [names.add(match_name(station[1])) for station in found]
    label = [labels.add(*rows[index]) for index in town_label]
    save("stations", code=pack([station[0] for station in found]),
         display=pack([tidy(station[1]) for station in found]), names=names.packed(), name=np.array(ids, np.int32), lat=lat, lon=lon, label=np.array(label, np.uint16),
         labels=pack_json(labels.rows()))

    index_of = {spot(station[3], station[2]): index for index, station in enumerate(found)}
    stops, hours, offset, speeds, trains = [], [], [0], [], []
    for train in json.loads((RAW / "trains.json").read_text(encoding="utf-8"))["features"]:
        line = (train.get("geometry") or {}).get("coordinates") or []
        about = train["properties"]
        total = (about["duration_h"] or 0) + (about["duration_m"] or 0) / 60
        if len(line) < 2 or not total:
            continue
        points = np.array([point[:2] for point in line])
        steps = distance_km(points[:-1, 1], points[:-1, 0], points[1:, 1], points[1:, 0])
        along = np.concatenate([[0.0], np.cumsum(steps)])
        if along[-1] <= 0:
            continue
        stops += [index_of[spot(point[0], point[1])] for point in line]
        hours += list(along / along[-1] * total)
        offset.append(len(stops))
        speeds.append(along[-1] / total)
        trains.append(f"{about['number']} {tidy(about['name'])}")
    save("routes", station=np.array(stops, np.uint16), hours=np.array(hours, np.float32),
         offset=np.array(offset, np.int32), trains=pack(trains), median_kmh=np.array(np.median(speeds), np.float32))
    print(f"{len(found):,} stations, {len(trains):,} trains, median speed {np.median(speeds):.1f} km/h")


if __name__ == "__main__":
    main()
