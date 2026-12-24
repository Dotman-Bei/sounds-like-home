"""Build geonames.npz (towns and villages) and natural.npz (rivers, hills and lakes). CC BY 4.0."""

import io
import re
import zipfile
from collections import defaultdict

import numpy as np

from slh.blob import pack, pack_json
from slh.text import normalise
from tools.names import RAW, LabelTable, NameTable, nearest_station, save

NOT_NAMES = {"link", "wkdt", "post", "iata", "icao", "unlc", "abbr", "tcid", "faac"}
KINDS = ["river", "lake", "hill", "natural feature"]


def feature_kind(code: str) -> int:
    if code.startswith(("STM", "CNL", "RV")):
        return 0
    if code.startswith(("LK", "RSV", "PND", "LGN")):
        return 1
    if code.startswith(("HLL", "MT", "PK", "RDG", "RK")):
        return 2
    return 3


def short(name: str) -> str:
    """"State of Rājasthān" is shown as "Rājasthān", and "District Rampur" as "Rampur"."""
    name = re.sub(r"^(State of|Union Territory of|National Capital Territory of|District) ", "", name)
    return re.sub(r" District$", "", name)


def table(member: str, archive: str):
    with zipfile.ZipFile(RAW / archive).open(member) as raw:
        for line in io.TextIOWrapper(raw, encoding="utf-8"):
            yield line.rstrip("\n").split("\t")


def main() -> None:
    aliases: dict[str, list[str]] = defaultdict(list)
    for row in table("IN.txt", "geonames_alternates_IN.zip"):
        if row[2] not in NOT_NAMES:
            aliases[row[1]].append(row[3])

    states: dict[str, tuple[str, str]] = {}
    districts: dict[tuple[str, str], tuple[str, str]] = {}
    places, natural = [], []
    for row in table("IN.txt", "geonames_IN.zip"):
        if row[6] == "P":
            places.append((row[0], row[1], float(row[4]), float(row[5]), row[10], row[11], int(row[14] or 0)))
        elif row[6] in ("H", "T"):
            natural.append((row[1], float(row[4]), float(row[5]), feature_kind(row[7])))
        elif row[7] == "ADM1":
            states[row[10]] = (row[0], row[1])
        elif row[7] == "ADM2":
            districts[(row[10], row[11])] = (row[0], row[1])

    names, labels = NameTable(), LabelTable()
    label_of: dict[tuple[str, str], int] = {}
    alias_place, alias_name = [], []
    columns = defaultdict(list)
    for index, (key, name, lat, lon, admin1, admin2, population) in enumerate(places):
        place_name = names.add(name)
        if (admin1, admin2) not in label_of:
            district = districts.get((admin1, admin2), ("", ""))[1]
            label_of[(admin1, admin2)] = labels.add("", short(district), short(states.get(admin1, ("", ""))[1]))
        for column, value in (("name", place_name), ("lat", lat), ("lon", lon),
                              ("label", label_of[(admin1, admin2)]), ("pop", population)):
            columns[column].append(value)
        for alias in {names.add(other) for other in aliases.get(key, []) if normalise(other)} - {place_name}:
            alias_place.append(index)
            alias_name.append(alias)

    def region(key: str, name: str, kind: str, members: list[int]) -> dict:
        spellings = {normalise(other) for other in [name, short(name), *aliases.get(key, [])]} - {""}
        return {"name": short(name), "kind": kind, "names": sorted(spellings), "labels": sorted(set(members))}

    regions = [region(key, name, "state", [v for (a, _), v in label_of.items() if a == admin1])
               for admin1, (key, name) in states.items()]
    regions += [region(key, name, "district", [label_of[code]])
                for code, (key, name) in districts.items() if code in label_of]

    lat, lon = np.array(columns["lat"], np.float32), np.array(columns["lon"], np.float32)
    save("geonames", display=pack([place[1] for place in places]), names=names.packed(),
         name=np.array(columns["name"], np.int32), lat=lat, lon=lon, station=nearest_station(lat, lon),
         label=np.array(columns["label"], np.uint16),
         pop=np.array(columns["pop"], np.uint32), labels=pack_json(labels.rows()), regions=pack_json(regions),
         alias_place=np.array(alias_place, np.int32), alias_name=np.array(alias_name, np.int32))
    natural_names = NameTable()
    ids = [natural_names.add(row[0]) for row in natural]
    save("natural", display=pack([row[0] for row in natural]), names=natural_names.packed(),
         name=np.array(ids, np.int32), lat=np.array([row[1] for row in natural], np.float32),
         lon=np.array([row[2] for row in natural], np.float32), kind=np.array([row[3] for row in natural], np.uint8),
         kinds=pack_json(KINDS))
    print(f"{len(places):,} places, {len(alias_place):,} other spellings, {len(natural):,} natural features, "
          f"{len(regions)} states and districts")


if __name__ == "__main__":
    main()
