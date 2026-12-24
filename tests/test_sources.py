import json
from pathlib import Path

from tools.fetch_sources import RECORD, SOURCES, split_ranges


def test_ranges_cover_the_file_once():
    for size, parts in ((10, 3), (1_000_003, 14), (5, 14)):
        spans = split_ranges(size, parts)
        assert [byte for start, end in spans for byte in range(start, end + 1)][:50] == list(range(min(size, 50)))
        assert sum(end - start + 1 for start, end in spans) == size


def test_every_source_is_recorded_with_its_licence():
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    assert set(record) == set(SOURCES)
    for entry in record.values():
        assert entry["licence"] and entry["credit"] and entry["downloaded"] and len(entry["sha256"]) == 64


def test_raw_downloads_are_not_committed():
    assert "data/raw/" in Path(".gitignore").read_text(encoding="utf-8").splitlines()
