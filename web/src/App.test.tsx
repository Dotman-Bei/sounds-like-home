import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { existsSync, readFileSync } from "node:fs";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";

beforeEach(() => vi.stubGlobal("scrollTo", vi.fn()));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const open = (path: string) => render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);

test("About credits every source with its licence and names no endorsement", () => {
  open("/about");
  expect(document.title).toBe("About · Sounds Like Home");
  const text = document.body.textContent ?? "";
  for (const words of ["© OpenStreetMap contributors", "ODbL", "CC BY 4.0", "GODL-India", "CC0", "Saroo Brierley", "have not endorsed it", "Child Welfare Committee", "outside AI model"]) {
    expect(text).toContain(words);
  }
});

test("an unknown address says so, and a link moves the focus to the new page", () => {
  open("/nowhere");
  expect(screen.getByRole("heading", { level: 1 }).textContent).toContain("no page at this address");
  fireEvent.click(screen.getByRole("link", { name: "About this project" }));
  expect(document.title).toBe("About · Sounds Like Home");
  expect(document.activeElement).toBe(screen.getByRole("main"));
});

test("the page file asks for nothing from another website", () => {
  expect(readFileSync("index.html", "utf-8")).not.toMatch(/https?:/);
});

test("only the Story page and its bar use the whole width of the window", () => {
  for (const [path, wide] of [["/", false], ["/story", true], ["/results", false], ["/about", false]] as const) {
    open(path);
    expect(screen.getByRole("banner").firstElementChild?.classList.contains("bar-wide"), path).toBe(wide);
    cleanup();
  }
});

test("the fonts of the first view are asked for early, and are files that the styles use", () => {
  const early = [...readFileSync("index.html", "utf-8").matchAll(/rel="preload" as="font"[^>]*href="\/([^"]+)"/g)].map((found) => found[1] ?? "");
  expect(early.length).toBeGreaterThan(0);
  const styles = readFileSync("src/ui/fonts.css", "utf-8");
  for (const file of early) {
    expect(existsSync(file), file).toBe(true);
    expect(styles).toContain(file.split("/").at(-1));
  }
});
