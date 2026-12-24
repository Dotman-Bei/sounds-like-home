import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { CLUE, SHORTLIST, fakeServer } from "./testing";
import { useFind } from "./useFind";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const READ = { clues: [CLUE], dropped: 1, left_today: 299 };

test("notes become clues, and the clues are ranked", async () => {
  const sent = fakeServer({ "read-notes": READ, rank: SHORTLIST });
  const { result } = renderHook(useFind);
  act(() => result.current.setNotes("the village is Tamsole"));
  await act(() => result.current.read());
  expect(result.current.clues).toEqual([CLUE]);
  expect(result.current).toMatchObject({ found: 1, dropped: 1, leftToday: 299 });
  await waitFor(() => expect(result.current.shortlist).toEqual(SHORTLIST));
  expect(sent.map((request) => request.path)).toEqual(["read-notes", "rank"]);
  expect(result.current.ranking).toBe(false);
});

test("typed clues work without the AI reader and stay when notes are read again", async () => {
  const sent = fakeServer({ "read-notes": READ, rank: SHORTLIST });
  const { result } = renderHook(useFind);
  act(() => result.current.add("near"));
  expect(result.current.clues).toEqual([{ id: "t1", kind: "near", names: [""], hours: null, quote: "" }]);
  act(() => result.current.change("t1", { names: ["Birpat"] }));
  await waitFor(() => expect(result.current.shortlist).not.toBeNull());
  expect(sent).toHaveLength(1);
  act(() => result.current.setNotes("text"));
  await act(() => result.current.read());
  await act(() => result.current.read());
  expect(result.current.clues.map((clue) => clue.id)).toEqual(["c1", "t1"]);
});

test("quick changes lead to one ranking request", async () => {
  const sent = fakeServer({ rank: SHORTLIST });
  const { result } = renderHook(useFind);
  act(() => result.current.add("name"));
  for (const name of ["T", "Ta", "Tam"]) act(() => result.current.change("t1", { names: [name] }));
  await waitFor(() => expect(result.current.shortlist).not.toBeNull());
  expect(sent).toHaveLength(1);
  expect(sent[0]?.body).toMatchObject({ clues: [{ names: ["Tam"] }] });
});

test("when the AI reader is off the message is shown and nothing else is lost", async () => {
  fakeServer({ "read-notes": [503, { error: { code: "ai_unavailable", message: "Not available." } }], rank: SHORTLIST });
  const { result } = renderHook(useFind);
  act(() => result.current.add("name"));
  act(() => result.current.setNotes("text"));
  await act(() => result.current.read());
  expect(result.current.readError).toBe("Not available.");
  expect(result.current.reading).toBe(false);
  expect(result.current.notes).toBe("text");
  expect(result.current.clues).toHaveLength(1);
});

test("a reading without clues is told apart from no reading, even with typed clues", async () => {
  let empty = true;
  fakeServer({
    rank: SHORTLIST,
    "read-notes": () => (empty ? { clues: [], dropped: 2, left_today: 5 } : [429, { error: { code: "daily_limit", message: "Limit." } }]),
  });
  const { result } = renderHook(useFind);
  expect(result.current.found).toBeNull();
  act(() => result.current.add("name"));
  act(() => result.current.setNotes("text"));
  await act(() => result.current.read());
  expect(result.current).toMatchObject({ found: 0, dropped: 2, leftToday: 5 });
  empty = false;
  await act(() => result.current.read());
  expect(result.current).toMatchObject({ found: null, dropped: null, readError: "Limit." });
});

test("a failed ranking hides the old list and can be tried again", async () => {
  let down = true;
  fakeServer({ rank: () => (down ? [503, { error: { code: "loading", message: "Still loading." } }] : SHORTLIST) });
  const { result } = renderHook(useFind);
  act(() => result.current.add("name"));
  act(() => result.current.change("t1", { names: ["Tamsole"] }));
  await waitFor(() => expect(result.current.rankError).toBe("Still loading."));
  expect(result.current.shortlist).toBeNull();
  down = false;
  act(() => result.current.retryRank());
  await waitFor(() => expect(result.current.shortlist).toEqual(SHORTLIST));
  expect(result.current.rankError).toBeNull();
});

test("an answered question becomes a clue and is not asked again", async () => {
  const sent = fakeServer({ rank: SHORTLIST });
  const { result } = renderHook(useFind);
  act(() => result.current.add("name"));
  act(() => result.current.change("t1", { names: ["Tamsole"] }));
  await waitFor(() => expect(result.current.question?.id).toBe("town"));
  act(() => result.current.answer(["Birpat"], null));
  expect(result.current.question).toBeNull(); // gone at once, so it cannot be answered twice
  act(() => result.current.answer(["Birpat"], null));
  expect(result.current.clues).toHaveLength(2);
  expect(result.current.clues[1]).toMatchObject({ kind: "near", names: ["Birpat"] });
  await waitFor(() => expect(sent).toHaveLength(2));
  expect(sent[1]?.body).toMatchObject({ asked: ["town"], clues: [{ id: "t1" }, { id: "t2" }] });
});

test("clearing removes everything, and nothing is ever kept in the browser", async () => {
  fakeServer({ "read-notes": READ, rank: SHORTLIST });
  const { result } = renderHook(useFind);
  act(() => result.current.setNotes("the village is Tamsole"));
  await act(() => result.current.read());
  await waitFor(() => expect(result.current.shortlist).not.toBeNull());
  expect(localStorage.length + sessionStorage.length).toBe(0);
  expect(document.cookie + window.location.search + window.location.hash).toBe("");
  act(() => result.current.clear());
  expect(result.current).toMatchObject({ notes: "", clues: [], shortlist: null, dropped: null, question: null });
});
