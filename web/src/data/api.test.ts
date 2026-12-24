import { afterEach, expect, test, vi } from "vitest";
import { ApiError, getResults, messageOf, rank, readNotes } from "./api";
import { CLUE, SHORTLIST, fakeServer } from "./testing";

afterEach(() => vi.unstubAllGlobals());

test("a ranking request sends only what the server accepts", async () => {
  const sent = fakeServer({ rank: SHORTLIST });
  expect(await rank([CLUE], "stations", ["town"])).toEqual(SHORTLIST);
  expect(sent).toEqual([{ path: "rank", body: {
    clues: [{ id: "c1", kind: "name", names: ["Tamsole"], hours: null }], scope: "stations", asked: ["town"],
  } }]);
});

test("the server's own message is shown when it refuses", async () => {
  fakeServer({ "read-notes": [429, { error: { code: "daily_limit", message: "Limit reached." } }] });
  const error: unknown = await readNotes("text").catch((problem: unknown) => problem);
  expect(error).toBeInstanceOf(ApiError);
  expect(error).toMatchObject({ code: "daily_limit", message: "Limit reached." });
});

test("a server that is down or answers nonsense gives a clear message", async () => {
  fakeServer({ results: new TypeError("Failed to fetch") });
  await expect(getResults()).rejects.toMatchObject({ code: "offline" });
  fakeServer({ results: [500, "oops"] });
  await expect(getResults()).rejects.toMatchObject({ code: "server" });
  vi.stubGlobal("fetch", async () => new Response("<html>"));
  await expect(getResults()).rejects.toMatchObject({ code: "server" });
  expect(messageOf(new Error("internal detail"))).not.toContain("internal detail");
});

test("a request that was stopped is not reported as a failure of the server", async () => {
  fakeServer({ results: {} });
  const stop = new AbortController();
  stop.abort();
  await expect(getResults(stop.signal)).rejects.toMatchObject({ name: "AbortError" });
});
