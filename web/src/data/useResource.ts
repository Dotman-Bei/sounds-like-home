/** Load one thing when a page opens. */

import { useCallback, useEffect, useState } from "react";
import { messageOf, wasStopped } from "./api";

export type Resource<T> =
  | { state: "loading"; data: null; error: null; retry: () => void }
  | { state: "ready"; data: T; error: null; retry: () => void }
  | { state: "failed"; data: null; error: string; retry: () => void };

type Found<T> = { data: T } | { error: string } | null;

/** `load` must be the same function on every render, such as `getResults` from ./api. */
export function useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> {
  const [found, setFound] = useState<Found<T>>(null);
  const [attempt, setAttempt] = useState(0);
  const retry = useCallback(() => setAttempt((count) => count + 1), []);

  useEffect(() => {
    const stop = new AbortController();
    setFound(null);
    load(stop.signal).then(
      (data) => { if (!stop.signal.aborted) setFound({ data }); },
      (error: unknown) => { if (!stop.signal.aborted && !wasStopped(error)) setFound({ error: messageOf(error) }); },
    );
    return () => stop.abort();
  }, [load, attempt]);

  if (found === null) return { state: "loading", data: null, error: null, retry };
  if ("error" in found) return { state: "failed", data: null, error: found.error, retry };
  return { state: "ready", data: found.data, error: null, retry };
}
