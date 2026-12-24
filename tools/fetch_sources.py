"""Download the open data files into data/raw/. Files that are already there are kept."""

import datetime
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

RAW = Path("data/raw")
RECORD = Path("data/sources/sources.json")
PARTS = 14  # some of these hosts are slow per connection, so big files come in parallel pieces
AGENT = {"User-Agent": "place-data-builder/1.0"}

_RAIL = "https://raw.githubusercontent.com/datameet/railways/master/"
_GEONAMES = "https://download.geonames.org/export/dump/"
SOURCES = {
    "stations.json": (_RAIL + "stations.json", "datameet/railways", "CC0"),
    "trains.json": (_RAIL + "trains.json", "datameet/railways", "CC0"),
    "geonames_IN.zip": (_GEONAMES + "IN.zip", "GeoNames", "CC BY 4.0"),
    "geonames_alternates_IN.zip": (_GEONAMES + "alternatenames/IN.zip", "GeoNames", "CC BY 4.0"),
    "lgd_villages.zip": (
        "https://raw.githubusercontent.com/planemad/india-local-government-directory/master/village-directory.csv.zip",
        "Local Government Directory, via planemad/india-local-government-directory",
        "GODL-India",
    ),
    "osm_populated_places.zip": (
        "https://production-raw-data-api.s3.amazonaws.com/ISO3/IND/populated_places/"
        "hotosm_ind_populated_places_osm_geojson.zip",
        "OpenStreetMap contributors, via the Humanitarian Data Exchange",
        "ODbL",
    ),
}


def split_ranges(size: int, parts: int) -> list[tuple[int, int]]:
    """Cut a file of `size` bytes into inclusive byte ranges that cover it exactly once."""
    step = max(1, -(-size // parts))
    return [(start, min(size, start + step) - 1) for start in range(0, size, step)]


def download(url: str) -> bytes:
    with httpx.Client(headers=AGENT, follow_redirects=True, timeout=120) as client:
        head = client.head(url)
        head.raise_for_status()
        size = int(head.headers.get("content-length", 0))
        if size < 1_000_000 or head.headers.get("accept-ranges") != "bytes":
            reply = client.get(url)
            reply.raise_for_status()
            return reply.content

        def piece(span: tuple[int, int]) -> bytes:
            for attempt in range(4):
                try:
                    reply = client.get(url, headers={"Range": f"bytes={span[0]}-{span[1]}"})
                    if reply.status_code == 206 and len(reply.content) == span[1] - span[0] + 1:
                        return reply.content
                except httpx.TransportError:
                    if attempt == 3:
                        raise
            raise RuntimeError(f"could not download bytes {span} of {url}")

        with ThreadPoolExecutor(PARTS) as pool:
            return b"".join(pool.map(piece, split_ranges(size, PARTS)))


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    record = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    for name, (url, credit, licence) in SOURCES.items():
        path = RAW / name
        if not path.exists():
            print(f"downloading {name}", flush=True)
            body = download(url)
            partial = path.with_suffix(".part")
            partial.write_bytes(body)
            partial.replace(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if record.get(name, {}).get("sha256") != digest:
            day = datetime.datetime.fromtimestamp(path.stat().st_mtime, datetime.UTC).date().isoformat()
            record[name] = {"url": url, "credit": credit, "licence": licence, "downloaded": day,
                            "bytes": path.stat().st_size, "sha256": digest}
        print(f"{name}: {path.stat().st_size:,} bytes, sha256 {digest[:12]}")
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("sources ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
