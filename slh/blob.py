"""Keep a long list of short texts as one block of bytes, so a million names stay small in memory."""

import json

import numpy as np


def pack(texts: list[str]) -> np.ndarray:
    joined = "".join(" ".join(text.split()) + "\n" for text in texts)
    return np.frombuffer(joined.encode("utf-8"), np.uint8)


def pack_json(value: object) -> np.ndarray:
    return np.frombuffer(json.dumps(value, ensure_ascii=False).encode("utf-8"), np.uint8)


def unpack_json(blob: np.ndarray) -> object:
    return json.loads(blob.tobytes().decode("utf-8"))


class Strings:
    """Read-only list of texts made by `pack`."""

    def __init__(self, blob: np.ndarray):
        self._blob = blob
        self._ends = np.flatnonzero(blob == 10).astype(np.int32)

    def __len__(self) -> int:
        return len(self._ends)

    def __getitem__(self, index: int) -> str:
        if not 0 <= index < len(self._ends):
            raise IndexError(index)
        start = 0 if index == 0 else int(self._ends[index - 1]) + 1
        return self._blob[start : int(self._ends[index])].tobytes().decode("utf-8")

    def all(self) -> list[str]:
        return self._blob.tobytes().decode("utf-8").split("\n")[:-1]
