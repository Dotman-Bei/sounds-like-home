"""Distances on the ground, in kilometres."""

import numpy as np

EARTH_KM = 6371.0


def distance_km(lat1, lon1, lat2, lon2) -> np.ndarray:
    """Great-circle distance. Any argument may be a number or an array."""
    a, b, c, d = (np.radians(np.asarray(value, np.float64)) for value in (lat1, lon1, lat2, lon2))
    h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def unit_vectors(lat, lon) -> np.ndarray:
    """Points on a unit sphere, so that a nearest-neighbour search works in straight lines."""
    a, b = np.radians(np.asarray(lat, np.float64)), np.radians(np.asarray(lon, np.float64))
    return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], axis=1)
