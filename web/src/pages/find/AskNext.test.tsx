import { cleanup, configure, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { SHORTLIST, STATIONS, fakeServer } from "../../data/testing";
import { FindPage } from "../Find";

beforeEach(() => vi.stubGlobal("matchMedia", () => ({ matches: true })));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

configure({ asyncUtilTimeout: 4000 }); // slow computers
const TRAIN = { id: "train", text: "Did you travel by train?", answer_kind: "travel", why: "The hours differ." };

async function open() {
  const sent = fakeServer({
    health: { ready: true, ai: false, max_notes: 4000, daily_limit: 300 }, stations: STATIONS, examples: [],
    rank: (body: unknown) => ({ ...SHORTLIST, next_question: (body as { asked: string[] }).asked.includes("town") ? TRAIN : SHORTLIST.next_question }),
  });
  render(<MemoryRouter><FindPage /></MemoryRouter>);
  fireEvent.click(screen.getByRole("button", { name: "A name" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Name, as it was said" }), { target: { value: "Tamsole" } });
  await screen.findByRole("heading", { name: "What was the nearest big town or market called?" });
  return sent;
}
const inAsk = (name: string) => document.querySelector<HTMLInputElement>(`.ask input[id="${[...document.querySelectorAll<HTMLLabelElement>(".ask label")].find((label) => label.textContent === name)?.htmlFor}"]`)!;

test("an answer becomes a clue, and the next question follows", async () => {
  const sent = await open();
  fireEvent.click(screen.getByRole("button", { name: "Add this clue" }));
  expect(screen.getByRole("alert").textContent).toBe("Add a name.");
  fireEvent.change(inAsk("Name, as it was said"), { target: { value: "Birpat" } });
  fireEvent.click(screen.getByRole("button", { name: "Add this clue" }));
  await screen.findByRole("heading", { name: "Did you travel by train?" });
  const last = sent.filter((request) => request.path === "rank").at(-1);
  expect(last?.body).toMatchObject({ asked: ["town"], clues: [{ kind: "name" }, { kind: "near", names: ["Birpat"] }] });
  fireEvent.change(inAsk("City"), { target: { value: "Kolvihar" } });
  fireEvent.click(screen.getByRole("button", { name: "Add this clue" }));
  expect(screen.getByRole("alert").textContent).toBe("Add how many hours it took.");
});

test("a question can be skipped without adding a clue", async () => {
  const sent = await open();
  fireEvent.click(screen.getByRole("button", { name: "Not known, skip" }));
  await waitFor(() => expect(sent.at(-1)?.body).toMatchObject({ asked: ["town"], clues: [{ kind: "name" }] }));
});
