"""Run everything on this computer: uv run python -m slh"""

import shutil
import subprocess
import sys

import uvicorn

from slh.server import PAGES, ROOT

HOST, PORT = "127.0.0.1", 8000


def build_pages() -> None:
    """Build the web pages the first time. Needs Node; without it the API still runs."""
    npm = shutil.which("npm")
    if (PAGES / "index.html").exists() or not (ROOT / "web" / "index.html").exists():
        return
    if npm is None:
        print("Node is not installed, so the pages cannot be built. The API will still run.")
        return
    print("Building the pages (first run only)...", flush=True)
    for command in ([npm, "ci"], [npm, "run", "build"]):
        if subprocess.run(command, cwd=ROOT / "web").returncode:
            raise SystemExit("The pages could not be built. See the messages above.")


def main() -> None:
    build_pages()
    print(f"Sounds Like Home is at http://{HOST}:{PORT}  (Ctrl+C stops it)", flush=True)
    uvicorn.run("app:app", host=HOST, port=PORT, access_log=False, log_level="warning")


if __name__ == "__main__":
    sys.exit(main())
