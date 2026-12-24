"""Open every page in a real browser, check it, and save pictures in docs/design/build/.

    uv run --with playwright==1.66.0 python -X utf8 -m tools.screens

Builds the pages and starts its own copy of the app on a free port, without the AI key, so nothing is sent to an AI
model. Add an address, such as http://127.0.0.1:8000, to look at a copy that is already running.
"""

import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.sync_api import Browser, Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "design" / "build"
RECORDING, DESKTOP, PHONE = (1920, 1080), (1440, 900), (390, 844)
LOAD_SECONDS = 90


def build() -> None:
    npm = shutil.which("npm")
    if npm is None or subprocess.run([npm, "run", "build"], cwd=ROOT / "web").returncode:
        raise SystemExit("The pages could not be built.")


def start() -> tuple[subprocess.Popen, str]:
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    settings = {name: value for name, value in os.environ.items() if name != "ADAPTION_API_KEY"}
    command = [sys.executable, "-X", "utf8", "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(port),
               "--no-access-log", "--log-level", "warning"]
    return subprocess.Popen(command, cwd=ROOT, env=settings), f"http://127.0.0.1:{port}"


def wait_until_ready(url: str) -> None:
    end = time.monotonic() + LOAD_SECONDS
    while time.monotonic() < end:
        try:
            if httpx.get(f"{url}/api/health", timeout=5).json()["ready"]:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    raise SystemExit("The server did not become ready.")


class Look:
    """One page in one window size, with everything that went wrong in it."""

    def __init__(self, browser: Browser, url: str, path: str, size: tuple[int, int]):
        self.name, self.problems = f"{path} at {size[0]}", []
        self.page: Page = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
        self.page.on("request", lambda request: self.outside(request.url, url))
        self.page.on("pageerror", lambda error: self.problems.append(f"error: {error}"))
        self.page.on("console", lambda message: message.type == "error" and self.problems.append(message.text))
        self.page.goto(url + path)
        self.page.wait_for_load_state("networkidle")

    def outside(self, address: str, url: str) -> None:
        if not address.startswith((url, "data:", "blob:")):
            self.problems.append(f"asks another website: {address}")

    def save(self, name: str, whole: bool = False) -> None:
        self.page.wait_for_timeout(400)
        if whole:
            self.page.evaluate("window.scrollTo(0, 0)")
        self.page.screenshot(path=OUT / f"{name}.png", full_page=whole)

    def done(self) -> list[str]:
        extra = self.page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        if extra > 0:
            self.problems.append(f"is {extra} px too wide")
        self.page.close()
        return [f"{self.name}: {problem}" for problem in self.problems]


def look_at_story(browser: Browser, url: str) -> list[str]:
    look = Look(browser, url, "/story", RECORDING)
    page = look.page
    next_button = page.get_by_role("button", name="Next")
    page.locator('button[aria-disabled="false"]', has_text="Next").wait_for(timeout=30_000)  # all stations are there
    look.save("story-start")
    for clue in (1, 2, 3):
        page.keyboard.press("ArrowRight")
        page.get_by_text(f"After clue {clue}").wait_for(timeout=20_000)
        look.save(f"story-clue-{clue}")
    page.keyboard.press("ArrowRight")
    look.save("story-answer")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    look.save("story-end")
    box = next_button.bounding_box()
    if next_button.get_attribute("aria-disabled") != "true":
        look.problems.append("the story does not end after three clues, the answer and two closing lines")
    if box is None or box["y"] + box["height"] > RECORDING[1]:
        look.problems.append("the controls do not fit on the recording screen")
    return look.done()


def look_at_find(browser: Browser, url: str, size: tuple[int, int], name: str) -> list[str]:
    """Clues are typed by hand. The names come from the invented English example."""
    look = Look(browser, url, "/", size)
    page = look.page
    page.get_by_role("button", name="English").wait_for()
    if size == DESKTOP:
        look.save("find-start")
    page.get_by_role("button", name="A name").click()
    page.get_by_role("textbox", name="Name, as it was said").first.fill("Rampoor")
    page.get_by_role("button", name="A train ride").click()
    page.get_by_role("textbox", name="City").first.fill("Delhi")
    page.get_by_role("textbox", name="Hours", exact=True).first.fill("10")
    page.locator('.places[aria-busy="false"] .line').first.wait_for(timeout=30_000)
    page.wait_for_timeout(2500)  # the last change is ranked too
    page.locator(".line > summary").first.click()
    look.save(name, whole=True)
    return look.done()


def look_at_text_page(browser: Browser, url: str, path: str, size: tuple[int, int], name: str) -> list[str]:
    look = Look(browser, url, path, size)
    if look.page.get_by_role("alert").count():
        look.problems.append("shows a problem")
    look.save(name, whole=True)
    return look.done()


def look_at_all(url: str) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        problems = look_at_story(browser, url)
        problems += look_at_text_page(browser, url, "/story", PHONE, "story-phone")
        problems += look_at_find(browser, url, DESKTOP, "find-list")
        problems += look_at_find(browser, url, PHONE, "find-phone")
        for path in ("/results", "/about"):
            problems += look_at_text_page(browser, url, path, DESKTOP, path[1:])
            problems += look_at_text_page(browser, url, path, PHONE, f"{path[1:]}-phone")
        browser.close()
    return problems


def main() -> None:
    if len(sys.argv) > 1:
        problems = look_at_all(sys.argv[1].rstrip("/"))
    else:
        build()
        server, url = start()
        try:
            wait_until_ready(url)
            problems = look_at_all(url)
        finally:
            server.terminate()
            server.wait()
    if problems:
        raise SystemExit("FAIL\n" + "\n".join(problems))
    print(f"PASS: all pages were opened and saved in {OUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
