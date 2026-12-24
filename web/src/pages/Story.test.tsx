import { act, cleanup, configure, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { PLACE, SHORTLIST, STATIONS, STORY, fakeServer } from "../data/testing";
import { StoryPage, describeResult } from "./Story";

configure({ asyncUtilTimeout: 4000 }); // slow computers
const WEIGHTS = [[0.6, 0.3, 0.1], [0.7, 0.2, 0.1]];
const leader = { ...PLACE, name: "Tamsol Jn", station_code: "TML" };
const ranked = (body: unknown) => ({
  ...SHORTLIST, scope: "stations", lines: [{ ...SHORTLIST.lines[0], place: leader }],
  weights: WEIGHTS[(body as { clues: unknown[] }).clues.length - 1],
});
const press = (key: string) => fireEvent.keyDown(window, { key });
const text = () => document.body.textContent ?? "";

beforeEach(() => vi.stubGlobal("matchMedia", () => ({ matches: true })));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the sentence describes the live result, whoever leads", () => {
  expect(describeResult("Birpat", 1, leader, 8697)).toBe("Birpat leads all 8,697 stations.");
  expect(describeResult("Birpat", 1200, leader, 8697)).toBe("Tamsol Jn leads. Birpat is number 1,200 of 8,697.");
  expect(describeResult("Birpat", null, leader, 8697)).toBe("");
});

test("the whole story runs from the keyboard, and a second place is told as a second place", async () => {
  fakeServer({ story: STORY, stations: STATIONS, rank: ranked });
  render(<StoryPage />);
  await screen.findByText("Once");
  await waitFor(() => expect(screen.getByRole("button", { name: "Next" }).getAttribute("aria-disabled")).toBe("false"));
  expect(text()).toContain("Searching");
  expect(screen.getByRole("button", { name: "Back" }).getAttribute("aria-disabled")).toBe("true");

  press("ArrowRight");
  expect(text()).toContain("Clue 1 of 2");
  press("ArrowRight"); // still ranking, so nothing is skipped
  expect(text()).toContain("Clue 1 of 2");
  await screen.findByText("Tamsol Jn leads. Birpat is number 2 of 3.");
  press("ArrowRight");
  await waitFor(() => expect(screen.getAllByText(/^After clue/)).toHaveLength(2));
  expect(text()).not.toContain("It was Birpat.");

  press("ArrowRight");
  expect(text()).toContain("It was Birpat.");
  press("ArrowRight");
  expect(text()).toContain("The end");
  expect(screen.getByRole("button", { name: "Next" }).getAttribute("aria-disabled")).toBe("true");
  press("ArrowLeft");
  expect(text()).toContain("It was Birpat.");

  fireEvent.click(screen.getByRole("button", { name: "Restart" }));
  expect(text()).toContain("Once");
  expect(screen.queryAllByText(/^After clue/)).toHaveLength(0);
  expect(text()).toContain("Not endorsed.");
});

test("a server that is down gives a message and a retry", async () => {
  let down = true;
  fakeServer({ story: STORY, rank: ranked, stations: () => (down ? [503, { error: { code: "loading", message: "Still loading." } }] : STATIONS) });
  render(<StoryPage />);
  expect((await screen.findByRole("alert")).textContent).toContain("Still loading.");
  down = false;
  await act(async () => fireEvent.click(screen.getByRole("button", { name: "Try again" })));
  await screen.findByText("Once");
  await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
});
