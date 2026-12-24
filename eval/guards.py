"""Keep the evaluation honest: settings are locked before new cases run, and the Lion case runs last."""

import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = Path("settings/lock.json")
LOCKED = [
    "settings/ranking.json", "settings/sound.json", "settings/ai.json",
    "slh/adaption.py", "slh/blob.py", "slh/clues.py", "slh/engine.py", "slh/geo.py", "slh/grid.py", "slh/guesser.py",
    "slh/guesses.py", "slh/places.py", "slh/score.py", "slh/search.py", "slh/settings.py", "slh/shortlist.py",
    "slh/sound.py", "slh/text.py",
    "eval/ask_ai.py", "eval/cases.py", "eval/fuzzy.py", "eval/hits.py", "eval/measure.py", "eval/spellings.py",
    "eval/cases/new.json", "eval/cases/tuning.json", "eval/cases/lion.json", "eval/spellings/held_out.json",
    "data/processed/geonames.npz", "data/processed/lgd.npz", "data/processed/natural.npz",
    "data/processed/osm.npz", "data/processed/routes.npz", "data/processed/stations.npz",
]


class NotAllowed(SystemExit):
    """The run order was not followed."""


def digest(path: Path) -> str:
    body = path.read_bytes()
    if path.suffix != ".npz":
        body = body.replace(b"\r\n", b"\n")  # the same text gives the same digest on every system
    return hashlib.sha256(body).hexdigest()


def git(*arguments: str, root: Path = ROOT) -> str:
    done = subprocess.run(["git", *arguments], cwd=root, capture_output=True, text=True, encoding="utf-8")
    return done.stdout.strip() if done.returncode == 0 else ""


def committed(path: Path, root: Path = ROOT) -> tuple[str, str] | None:
    """The commit and time that last touched a file, or None if it is missing, new or changed since."""
    if not (root / path).exists() or git("status", "--porcelain", "--", path.as_posix(), root=root):
        return None
    found = git("log", "-1", "--format=%H %cI", "--", path.as_posix(), root=root)
    return tuple(found.split(" ")) if found else None


def write_lock(root: Path = ROOT) -> dict:
    lock = {"locked_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "files": {name: digest(root / name) for name in LOCKED}}
    (root / LOCK).write_text(json.dumps(lock, indent=1) + "\n", encoding="utf-8", newline="\n")
    return lock


def changed_since_lock(root: Path = ROOT) -> list[str]:
    files = json.loads((root / LOCK).read_text(encoding="utf-8"))["files"]
    return [name for name, value in files.items() if not (root / name).exists() or digest(root / name) != value]


def require_lock(root: Path = ROOT) -> dict:
    """Stop unless the lock is committed and nothing it covers has changed."""
    commit = committed(LOCK, root)
    if commit is None:
        raise NotAllowed("Lock the settings and commit settings/lock.json before running this.")
    changed = changed_since_lock(root)
    if changed:
        raise NotAllowed("Changed since the settings were locked: " + ", ".join(changed))
    return {"commit": commit[0], "time": commit[1]}


def require_results(names: list[str], root: Path = ROOT) -> None:
    """Stop unless these result files are committed."""
    missing = [name for name in names if committed(Path("eval/results") / f"{name}.json", root) is None]
    if missing:
        raise NotAllowed("Commit these results first: " + ", ".join(missing))
