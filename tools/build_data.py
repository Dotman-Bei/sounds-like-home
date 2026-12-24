"""Download the sources if needed and rebuild every processed file. Nobody needs this to run the app."""

import time

from tools import build_geonames, build_lgd, build_osm, build_rail, fetch_sources


def main() -> None:
    fetch_sources.main()
    start = time.perf_counter()
    for step in (build_geonames, build_rail, build_lgd, build_osm):
        step.main()
    print(f"processed data ready in {time.perf_counter() - start:.0f} s")


if __name__ == "__main__":
    main()
