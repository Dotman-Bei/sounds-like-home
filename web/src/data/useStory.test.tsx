import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { SHORTLIST, STATIONS, STORY, fakeServer } from "./testing";
import { useStory } from "./useStory";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const WEIGHTS = [[0.6, 0.3, 0.1], [0.2, 0.7, 0.1]];
const ranked = (body: unknown) => {
  const { clues } = body as { clues: unknown[] };
  return { ...SHORTLIST, scope: "stations", weights: WEIGHTS[clues.length - 1] };
};

test("each step adds a clue and shows the rank that the server worked out", async () => {
  const sent = fakeServer({ story: STORY, stations: STATIONS, rank: ranked });
  const { result } = renderHook(useStory);
  expect(result.current.state).toBe("loading");
  await waitFor(() => expect(result.current.state).toBe("ready"));
  expect(result.current).toMatchObject({ step: 0, total: 2, home: 1, homeRank: null, finished: false, ranking: false });

  act(() => result.current.next());
  expect(result.current).toMatchObject({ step: 1, ranking: true });
  await waitFor(() => expect(result.current.homeRank).toBe(2));

  act(() => result.current.next());
  await waitFor(() => expect(result.current.finished).toBe(true));
  expect(result.current).toMatchObject({ homeRank: 1, rankedStep: 2, ranking: false });
  const requests = sent.filter((request) => request.path === "rank");
  expect(requests.map((request) => request.body)).toMatchObject([
    { scope: "stations", clues: [{ id: "c1" }] }, { scope: "stations", clues: [{ id: "c1" }, { id: "c2" }] }]);

  act(() => result.current.next()); // there is nothing after the last clue
  expect(result.current.step).toBe(2);
  act(() => result.current.back());
  await waitFor(() => expect(result.current.homeRank).toBe(2));
  act(() => result.current.restart());
  expect(result.current).toMatchObject({ step: 0, homeRank: null, result: null });
});

test("a failure is shown and can be tried again", async () => {
  let down = true;
  fakeServer({
    story: STORY, rank: ranked,
    stations: () => (down ? [503, { error: { code: "loading", message: "Still loading." } }] : STATIONS),
  });
  const { result } = renderHook(useStory);
  await waitFor(() => expect(result.current.state).toBe("failed"));
  expect(result.current.error).toBe("Still loading.");
  down = false;
  act(() => result.current.retry());
  await waitFor(() => expect(result.current.state).toBe("ready"));
});
