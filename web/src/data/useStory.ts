/**
 * Everything behind the Story page: clues are added one at a time, and the server ranks all stations again
 * after each one. Whatever rank comes back is what the page shows.
 */

import { useCallback, useEffect, useMemo, useState } from "react";
import { getStations, getStory, messageOf, rank, wasStopped } from "./api";
import type { Shortlist, Stations, Story } from "./types";
import { useResource } from "./useResource";
import { rankOf } from "./words";

export interface StoryState {
  state: "loading" | "ready" | "failed";
  error: string | null;
  retry: () => void;
  story: Story | null;
  stations: Stations | null;
  /** How many clues have been added: 0 at the start, `total` at the end. */
  step: number;
  total: number;
  next: () => void;
  back: () => void;
  restart: () => void;
  /** True while the stations are being ranked for this step. The result shown is then the last one. */
  ranking: boolean;
  /** The ranking for `rankedStep`, or null at step 0. */
  result: Shortlist | null;
  rankedStep: number;
  /** The number of the station in the story, for the arrays in `stations` and `result.weights`. */
  home: number | null;
  /** The rank of that station in `result`. */
  homeRank: number | null;
  finished: boolean;
}

export function useStory(): StoryState {
  const story = useResource(getStory);
  const stations = useResource(getStations);
  const [step, setStep] = useState(0);
  const [found, setFound] = useState<{ step: number; result: Shortlist | null }>({ step: 0, result: null });
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const total = story.data?.steps.length ?? 0;
  const ready = story.state === "ready" && stations.state === "ready";

  useEffect(() => {
    setError(null);
    if (!ready || step === 0) {
      setFound({ step: 0, result: null });
      return;
    }
    const stop = new AbortController();
    const clues = story.data.steps.slice(0, step).flatMap((part) => part.clues);
    rank(clues, "stations", [], stop.signal).then(
      (result) => { if (!stop.signal.aborted) setFound({ step, result }); },
      (problem: unknown) => { if (!stop.signal.aborted && !wasStopped(problem)) setError(messageOf(problem)); },
    );
    return () => stop.abort();
  }, [ready, story.data, step, attempt]);

  const home = useMemo(() => {
    const index = stations.data?.codes.indexOf(story.data?.station_code ?? "") ?? -1;
    return index < 0 ? null : index;
  }, [stations.data, story.data]);

  const problem = story.error ?? stations.error ?? error;
  const { retry: retryStory } = story;
  const { retry: retryStations } = stations;
  return {
    state: problem !== null ? "failed" : ready ? "ready" : "loading",
    error: problem,
    retry: useCallback(() => {
      if (ready) return setAttempt((count) => count + 1);
      retryStory();
      retryStations();
    }, [ready, retryStory, retryStations]),
    story: story.data,
    stations: stations.data,
    step,
    total,
    next: useCallback(() => setStep((now) => Math.min(now + 1, total)), [total]),
    back: useCallback(() => setStep((now) => Math.max(now - 1, 0)), []),
    restart: useCallback(() => setStep(0), []),
    ranking: ready && problem === null && found.step !== step,
    result: found.result,
    rankedStep: found.step,
    home,
    homeRank: home === null ? null : rankOf(found.result?.weights, home),
    finished: total > 0 && step === total && found.step === total,
  };
}
