"""Build lgd.npz, the official village list (GODL-India). It has no positions of its own."""

import csv
import io
import zipfile

import numpy as np

from slh.blob import pack, pack_json
from tools.names import RAW, LabelTable, NameTable, save, tidy


def main() -> None:
    names, labels = NameTable(), LabelTable()
    display, ids, label = [], [], []
    with zipfile.ZipFile(RAW / "lgd_villages.zip").open("village-directory.csv") as raw:
        rows = csv.reader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""))
        next(rows)
        for row in rows:
            if row[10].strip():
                display.append(tidy(row[10]))
                ids.append(names.add(row[10]))
                label.append(labels.add(row[7], row[4], row[1]))
    save("lgd", display=pack(display), names=names.packed(), name=np.array(ids, np.int32),
         label=np.array(label, np.uint16), labels=pack_json(labels.rows()))
    print(f"{len(display):,} official villages in {len(labels.rows()):,} sub-districts")


if __name__ == "__main__":
    main()
