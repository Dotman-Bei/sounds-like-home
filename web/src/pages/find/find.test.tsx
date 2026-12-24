import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { CLUE, SHORTLIST, fakeServer } from "../../data/testing";
import type { Clue, Health } from "../../data/types";
import type { Find } from "../../data/useFind";
import { Clues, HoursField, useOf } from "./Clues";
import { Notes, readingText } from "./Notes";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const HEALTH: Health = { ready: true, ai: true, max_notes: 20, daily_limit: 300 };
const find = (change: Partial<Find> = {}): Find => ({
  notes: "", setNotes: vi.fn(), read: vi.fn(async () => undefined), reading: false, readError: null, found: null, dropped: null,
  leftToday: null, clues: [], canAdd: true, add: vi.fn(), change: vi.fn(), remove: vi.fn(), shortlist: null, ranking: false,
  rankError: null, retryRank: vi.fn(), question: null, answer: vi.fn(), skip: vi.fn(), clear: vi.fn(), ...change,
});
const EXAMPLES = [{ id: "hi", language: "Hindi", label: "Not checked by a Hindi speaker", text: "नमस्ते" }];

test("the privacy warning is always beside the notes, in every state", () => {
  fakeServer({ examples: EXAMPLES });
  for (const change of [{}, { reading: true }, { readError: "Limit reached." }, { found: 0 }]) {
    render(<Notes find={find(change)} health={HEALTH} />);
    expect(document.body.textContent).toContain("These notes go to an outside AI model. Please leave out people’s names.");
    cleanup();
  }
});

test("an example shows its label, and notes that are too long cannot be sent", async () => {
  fakeServer({ examples: EXAMPLES });
  const state = find({ notes: "नमस्ते" });
  const { rerender } = render(<Notes find={state} health={HEALTH} />);
  fireEvent.click(await screen.findByRole("button", { name: "Hindi" }));
  expect(state.setNotes).toHaveBeenCalledWith("नमस्ते");
  expect(document.body.textContent).toContain("Not checked by a Hindi speaker");
  fireEvent.click(screen.getByRole("button", { name: "Read the notes" }));
  expect(state.read).toHaveBeenCalledOnce();
  rerender(<Notes find={find({ notes: "x".repeat(21) })} health={HEALTH} />);
  expect(screen.getByRole("button", { name: "Read the notes" })).toHaveProperty("disabled", true);
  expect(document.body.textContent).toContain("type the clues by hand below");
});

test("when the AI reader is off, the page says that typing still works", () => {
  fakeServer({ examples: EXAMPLES });
  render(<Notes find={find({ notes: "text" })} health={{ ...HEALTH, ai: false }} />);
  expect(document.body.textContent).toContain("You can still type clues by hand");
  expect(screen.getByRole("button", { name: "Read the notes" })).toHaveProperty("disabled", true);
});

test("the last reading is described", () => {
  expect(readingText({ found: null, dropped: null, leftToday: null })).toBeNull();
  expect(readingText({ found: 0, dropped: 2, leftToday: 1 })).toBe(
    "No clues were found in the notes. You can add them by hand below. 2 clues left out, because the words were not in the notes. 1 AI call left today for all visitors.");
});

test("every clue says whether it is used", () => {
  const spoken: Clue = { ...CLUE, id: "c9", kind: "other", names: ["Uplandic"] };
  expect(useOf(CLUE, SHORTLIST)).toBe("Used");
  expect(useOf(spoken, SHORTLIST)).toBe("Not used. Kept as a note only.");
  expect(useOf({ ...CLUE, names: [""] }, SHORTLIST)).toBe("Not used yet. Add a name.");
  expect(useOf(CLUE, { ...SHORTLIST, used: [], unused: [{ clue_id: "c1", reason: "No match." }] })).toBe("Not used. No match.");
  expect(useOf(CLUE, null)).toBe("Waiting to be ranked");
});

test("clues can be corrected, extended, removed and added", () => {
  const state = find({ clues: [CLUE] });
  render(<Clues find={state} />);
  expect(document.body.textContent).toContain("“the village is Tamsole”");
  fireEvent.change(screen.getByRole("textbox", { name: "Name, as it was said" }), { target: { value: "Tamsal" } });
  expect(state.change).toHaveBeenLastCalledWith("c1", { names: ["Tamsal"] });
  fireEvent.click(screen.getByRole("button", { name: "Add another version" }));
  expect(state.change).toHaveBeenLastCalledWith("c1", { names: ["Tamsole", ""] });
  fireEvent.change(screen.getByRole("combobox", { name: "Kind of clue" }), { target: { value: "near" } });
  expect(state.change).toHaveBeenLastCalledWith("c1", { kind: "near" });
  fireEvent.click(screen.getByRole("button", { name: /^Remove clue/ }));
  expect(state.remove).toHaveBeenCalledWith("c1");
  fireEvent.click(screen.getByRole("button", { name: "A train ride" }));
  expect(state.add).toHaveBeenCalledWith("travel");
});

test("the AI's guess is labelled and cannot be edited", () => {
  render(<Clues find={find({ clues: [{ id: "ai-guess", kind: "guess", names: ["Tamsol, Eastdist, Upland"], hours: null, quote: "" }] })} />);
  expect(document.body.textContent).toContain("Guessed by the AI model that read the notes");
  expect(screen.queryByRole("textbox")).toBeNull();
});

test("another detail shows its quote and note, and no empty box", () => {
  const detail: Clue = { id: "c4", kind: "other", names: [], hours: null, quote: "His family makes clay pots." };
  const { rerender } = render(<Clues find={find({ clues: [detail] })} />);
  expect(document.body.textContent).toContain("“His family makes clay pots.”");
  expect(document.body.textContent).toContain("Not used. Kept as a note only.");
  expect(screen.getByRole("combobox", { name: "Kind of clue" })).toHaveProperty("value", "other");
  expect(screen.queryByRole("textbox")).toBeNull();
  rerender(<Clues find={find({ clues: [{ ...detail, names: ["Uplandic"] }] })} />); // a typed name whose kind was changed
  expect(screen.getByText("Uplandic")).toBeDefined();
  expect(screen.queryByRole("textbox")).toBeNull();
});

test("hours can be typed with a comma, and an unfinished number stays in the box", () => {
  const change = vi.fn();
  render(<HoursField hours={null} change={change} label="Hours" />);
  const box = screen.getByRole("textbox", { name: "Hours" });
  fireEvent.change(box, { target: { value: "1,5" } });
  expect(change).toHaveBeenLastCalledWith(1.5);
  expect(box).toHaveProperty("value", "1,5");
  fireEvent.change(box, { target: { value: "" } });
  expect(change).toHaveBeenLastCalledWith(null);
});
