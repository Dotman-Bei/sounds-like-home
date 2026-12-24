import { cleanup, configure, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { PLACE, SHORTLIST, STATIONS, fakeServer } from "../data/testing";
import { FindPage, pinsOf } from "./Find";

configure({ asyncUtilTimeout: 4000 }); // slow computers
const HEALTH = { ready: true, ai: false, max_notes: 4000, daily_limit: 300 };
const LINE = SHORTLIST.lines[0]!;
const NEAR = { ...PLACE, id: 9, name: "Tamsola", position: "sub-district" as const };
const LIST = { ...SHORTLIST, next_question: null, too_little: "Add another clue.", lines: [
  { ...LINE, folded: [{ place: NEAR, evidence: LINE.evidence }], folded_count: 3 },
  { ...LINE, place: { ...NEAR, id: 10, lat: null, lon: null, position: "unknown" as const } }] };

beforeEach(() => vi.stubGlobal("matchMedia", () => ({ matches: true })));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const open = (answers: Record<string, unknown>) => {
  const sent = fakeServer({ health: HEALTH, stations: STATIONS, examples: [], rank: LIST, ...answers });
  render(<MemoryRouter><FindPage /></MemoryRouter>);
  return sent;
};
const typeName = (name: string) => {
  fireEvent.click(screen.getByRole("button", { name: "A name" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Name, as it was said" }), { target: { value: name } });
};

test("a typed clue gives a list with evidence, marks and the rules, without the AI", async () => {
  const sent = open({});
  expect(document.body.textContent).toContain("as soon as there is one clue");
  typeName("Tamsole");
  await screen.findByText("14 places searched. Share of the weight on the right");
  const text = document.body.textContent ?? "";
  for (const words of ["“Tamsol” sounds close to “Tamsole”.", "40%", "Position known only to its sub-district.", "Position not known.",
    "And 2 more.", "Add another clue.", "This is a shortlist, not an answer.", "Child Welfare Committee"]) {
    expect(text).toContain(words);
  }
  expect(sent.map((request) => request.path)).not.toContain("read-notes");
});

test("a failed ranking shows the message and can be tried again", async () => {
  let down = true;
  open({ rank: () => (down ? [503, { error: { code: "loading", message: "Still loading." } }] : LIST) });
  typeName("Tamsole");
  await screen.findByText("Still loading.");
  down = false;
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByText(/14 places searched/);
});

test("a server that is still starting, or cannot be reached, is reported", async () => {
  open({ health: { ...HEALTH, ready: false } });
  await screen.findByText(/still loading its place data/);
  cleanup();
  open({ health: new TypeError("down"), stations: new TypeError("down") });
  await waitFor(() => expect(screen.getAllByRole("alert").length).toBeGreaterThanOrEqual(2));
});

test("places without a position get no number on the plate, and the first line is drawn last", () => {
  expect(pinsOf(LIST).map((pin) => pin.text)).toEqual(["1"]);
  expect(pinsOf({ ...LIST, lines: [LINE, { ...LINE, place: NEAR }] }).map((pin) => pin.text)).toEqual(["2", "1"]);
  expect(pinsOf(null)).toEqual([]);
});
