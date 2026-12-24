"""Spread the pull of a few points smoothly over a map grid of India."""

import numpy as np

SOUTH, NORTH, WEST, EAST = 6.0, 38.0, 68.0, 98.5
KM_PER_DEGREE = 111.2
REACHES = 3.5  # beyond this many reaches the pull is under 0.3% and is ignored


class Grid:
    def __init__(self, step: float):
        self.step = step
        self.rows = round((NORTH - SOUTH) / step)
        self.columns = round((EAST - WEST) / step)

    def cells(self, lat: np.ndarray, lon: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Row and column of each point. Points off the map or without a position go to the nearest edge."""
        row = np.clip(np.nan_to_num((lat - SOUTH) / self.step), 0, self.rows - 1).astype(np.int32)
        column = np.clip(np.nan_to_num((lon - WEST) / self.step), 0, self.columns - 1).astype(np.int32)
        return row, column

    def spread(self, lat: np.ndarray, lon: np.ndarray, weight: np.ndarray, reach_km: float) -> np.ndarray:
        """At each cell, the strongest pull of any point: its weight, falling with distance on a bell curve."""
        out = np.zeros((self.rows, self.columns), np.float32)
        if not len(lat):
            return out
        source = np.zeros_like(out)
        np.maximum.at(source, self.cells(lat, lon), weight.astype(np.float32))
        half = max(1, int(np.ceil(REACHES * reach_km / KM_PER_DEGREE / self.step)))
        north_km = np.arange(-half, half + 1) * self.step * KM_PER_DEGREE
        rows, columns = np.nonzero(source)
        curves: dict[int, np.ndarray] = {}
        for row, column in zip(rows.tolist(), columns.tolist()):
            band = row // 50  # one degree or so: east-west distances barely change inside it
            if band not in curves:
                shrink = np.cos(np.radians(SOUTH + (band * 50 + 25) * self.step))
                wide = int(np.ceil(half / shrink))
                east_km = np.arange(-wide, wide + 1) * self.step * KM_PER_DEGREE * shrink
                curves[band] = np.exp(-(north_km[:, None] ** 2 + east_km[None, :] ** 2)
                                      / (2 * reach_km**2)).astype(np.float32)
            curve = curves[band]
            wide = curve.shape[1] // 2
            top, left = max(0, row - half), max(0, column - wide)
            window = out[top : row + half + 1, left : column + wide + 1]
            part = curve[top - row + half :, left - column + wide :][: window.shape[0], : window.shape[1]]
            np.maximum(window, part * source[row, column], out=window)
        return out
