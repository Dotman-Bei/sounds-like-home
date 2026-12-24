import { cleanup, configure, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { fakeServer } from "../data/testing";
import type { CaseGroup, CaseResult, Results } from "../data/types";
import { ResultsPage, guessShown, rankShown } from "./Results";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

configure({ asyncUtilTimeout: 4000 }); // slow computers
const CASE: CaseResult = {
  id: "new-01", title: "An invented case", note: "",
  clues: [{ kind: "travel", names: ["Kolvihar"], hours: 9, text: null }, { kind: "other", names: [], hours: null, text: "speaks Uplandic" }],
  home: { name: "Tamsol", sub_district: null, district: "Eastdist", state: "Upland", position: "exact" },
  sources: [{ publisher: "The Paper", date: "2020-01-02", url: "https://example.org/some-persons-name" }],
  ranks: {
    ranking: { folded: 4, unfolded: 9, first: null }, fuzzy: { folded: null, unfolded: 40000, first: null },
    ai: { rank: null, guesses: 10, problem: null },
  },
};
const group = (id: CaseGroup["id"], title: string, item: CaseResult): CaseGroup => ({
  id, title, counted: id === "new", cases: [item],
  totals: [{ method: "ranking", title: "Our ranking", view: "folded", top1: 0, top10: 1, top50: 1 },
    { method: "ai", title: "The AI model on its own", view: "guesses", top1: 0, top10: 0, top50: null }],
});
const RESULTS: Results = {
  made_at: "2026-12-25T09:00:00+00:00", lock: { commit: "abcdef0123456789", time: "2026-12-24T16:20:00+01:00" },
  changes_after_lock: [{ date: "2026-12-25", text: "A bug was fixed." }],
  claim: { outcome: "level", text: "About the same.", ranking: 1, ai: 0, cases: 1 },
  hit_rule: "Within 30 km.", ai_model: "big", searched: { stations: 3, places: 14 },
  groups: [group("new", "New cases", CASE), group("tuning", "Tuning cases", CASE),
    group("lion", "One known case", { ...CASE, ranks: { ...CASE.ranks, ai: null } })],
  lion_stations: { rank: 2, share: 0.1, first: "Birpat", rank_after_each_clue: [3, null, 2] },
  spelling_tests: [{ id: "spellings", title: "Held-out spellings", note: "A note.", count: 10,
    methods: [{ method: "sound", title: "Our sound-alike model", top1: 5, top10: 8, top50: 9 }] }],
  admissions: ["Case numbers are small."],
};

test("ranks and misses are written out", () => {
  expect(rankShown({ folded: 10, unfolded: 1234, first: null })).toEqual({ main: "10", more: "1,234 without folding", hit: true });
  expect(rankShown({ folded: null, unfolded: 40000, first: null })).toEqual({ main: "Past 2,000", more: "40,000 without folding", hit: false });
  expect(guessShown({ rank: null, guesses: 10, problem: null })).toMatchObject({ main: "Missed", hit: false });
  expect(guessShown({ rank: null, guesses: 0, problem: "timeout" })).toMatchObject({ main: "No answer", more: "timeout" });
  expect(guessShown(null).main).toBe("Not asked");
});

test("the page shows the claim, every group, the lock, the changes and the admissions", async () => {
  fakeServer({ results: RESULTS });
  render(<ResultsPage />);
  await screen.findByRole("heading", { level: 1, name: "About the same." });
  expect(screen.getAllByText("An invented case")).toHaveLength(3);
  const text = document.body.textContent ?? "";
  for (const words of ["Within 30 km.", "24 December 2026, 15:20 UTC", "abcdef0123", "A bug was fixed.", "Case numbers are small.",
    "By train to “Kolvihar”, about 9 hours", "speaks Uplandic (not used)", "Missed", "Past 2,000", "Not asked", "Held-out spellings", "50%"]) {
    expect(text).toContain(words);
  }
});

test("a link never shows its address, because that can hold a person's name", async () => {
  fakeServer({ results: RESULTS });
  render(<ResultsPage />);
  const links = await screen.findAllByRole("link", { name: "The Paper, 2 January 2020" });
  expect(links).toHaveLength(3);
  expect(document.body.textContent).not.toContain("some-persons-name");
});

test("the counts at the top are the ones that the claim is about", async () => {
  fakeServer({ results: RESULTS });
  render(<ResultsPage />);
  const section = await screen.findByRole("region", { name: "New cases" });
  expect(within(section).getAllByText("In the first ten, of 1 new cases")).toHaveLength(2);
});

test("missing results are said to be missing", async () => {
  fakeServer({ results: [404, { error: { code: "no_results", message: "The results have not been produced yet." } }] });
  render(<ResultsPage />);
  expect((await screen.findByRole("alert")).textContent).toContain("have not been produced yet");
});
