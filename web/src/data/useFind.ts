/**
 * Everything behind the Find page: notes, clues, the shortlist and the next question.
 * It all lives in memory. Nothing is written to browser storage or to the address bar.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { messageOf, rank, readNotes, wasStopped } from "./api";
import { MAX_CLUES, readyClues } from "./clues";
import type { Clue, ClueKind, NextQuestion, QuestionId, Shortlist } from "./types";

export const WAIT_MS = 300; // after the last change, before ranking again

export interface Find {
  notes: string;
  setNotes: (text: string) => void;
  /** Send the notes to the outside AI model. Replaces clues read earlier; typed clues stay. */
  read: () => Promise<void>;
  reading: boolean;
  readError: string | null;
  /** How many clues the last reading found: 0 means "no clues found". Null when there is no finished reading. */
  found: number | null;
  /** How many the last reading left out, mostly because their quote is not in the notes. */
  dropped: number | null;
  /** How many AI calls are left today for all visitors. Null until the first reading. */
  leftToday: number | null;

  clues: Clue[];
  /** False when no more clues can be typed. `answer` then does nothing. */
  canAdd: boolean;
  add: (kind: ClueKind) => void;
  change: (id: string, change: Partial<Pick<Clue, "kind" | "names" | "hours">>) => void;
  remove: (id: string) => void;

  shortlist: Shortlist | null;
  /** True while a newer ranking is on its way. `shortlist` is then out of date, so the page must say so. */
  ranking: boolean;
  rankError: string | null;
  retryRank: () => void;

  question: NextQuestion | null;
  /** Add the answer as a clue. The question is not asked again. */
  answer: (names: string[], hours: number | null) => void;
  skip: () => void;

  clear: () => void;
}

const isTyped = (clue: Clue) => clue.id.startsWith("t");

export function useFind(): Find {
  const [notes, setNotes] = useState("");
  const [reading, setReading] = useState(false);
  const [readError, setReadError] = useState<string | null>(null);
  const [found, setFound] = useState<number | null>(null);
  const [dropped, setDropped] = useState<number | null>(null);
  const [leftToday, setLeftToday] = useState<number | null>(null);
  const [clues, setClues] = useState<Clue[]>([]);
  const [asked, setAsked] = useState<QuestionId[]>([]);
  const [shortlist, setShortlist] = useState<Shortlist | null>(null);
  const [ranking, setRanking] = useState(false);
  const [rankError, setRankError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const typed = useRef(0);
  const readStop = useRef<AbortController | null>(null);

  // Only a change in what would be sent starts a new ranking.
  const request = useMemo(() => JSON.stringify({ clues: readyClues(clues), asked }), [clues, asked]);

  useEffect(() => {
    const { clues: ready, asked: done } = JSON.parse(request) as { clues: Clue[]; asked: QuestionId[] };
    setRankError(null);
    if (ready.length === 0) {
      setShortlist(null);
      setRanking(false);
      return;
    }
    const stop = new AbortController();
    setRanking(true);
    const timer = setTimeout(() => {
      rank(ready, "places", done, stop.signal).then(
        (found) => {
          if (stop.signal.aborted) return;
          setShortlist(found);
          setRanking(false);
        },
        (error: unknown) => {
          if (stop.signal.aborted || wasStopped(error)) return;
          setShortlist(null); // an old list next to new clues would mislead
          setRankError(messageOf(error));
          setRanking(false);
        },
      );
    }, WAIT_MS);
    return () => {
      clearTimeout(timer);
      stop.abort();
    };
  }, [request, attempt]);

  useEffect(() => () => readStop.current?.abort(), []);

  const read = useCallback(async () => {
    if (notes.trim() === "") return;
    readStop.current?.abort();
    const stop = new AbortController();
    readStop.current = stop;
    setReading(true);
    setReadError(null);
    setFound(null);
    setDropped(null);
    try {
      const answer = await readNotes(notes, stop.signal);
      if (stop.signal.aborted) return;
      setClues((old) => [...answer.clues, ...old.filter(isTyped)]);
      setFound(answer.clues.length);
      setDropped(answer.dropped);
      setLeftToday(answer.left_today);
    } catch (error) {
      if (stop.signal.aborted || wasStopped(error)) return;
      setReadError(messageOf(error));
    }
    setReading(false);
  }, [notes]);

  const append = useCallback((kind: ClueKind, names: string[], hours: number | null) => {
    typed.current += 1;
    const clue: Clue = { id: `t${typed.current}`, kind, names, hours, quote: "" };
    setClues((old) => (old.filter(isTyped).length < MAX_CLUES ? [...old, clue] : old));
  }, []);

  const canAdd = clues.filter(isTyped).length < MAX_CLUES;
  // An answered question goes away at once, before the next ranking arrives.
  const suggested = shortlist?.next_question ?? null;
  const question = suggested !== null && !asked.includes(suggested.id) ? suggested : null;
  const skip = useCallback(() => {
    if (question) setAsked((old) => (old.includes(question.id) ? old : [...old, question.id]));
  }, [question]);

  return {
    notes, setNotes, read, reading, readError, found, dropped, leftToday,
    clues,
    canAdd,
    add: useCallback((kind: ClueKind) => append(kind, [""], null), [append]),
    change: useCallback((id, change) => {
      setClues((old) => old.map((clue) => (clue.id === id ? { ...clue, ...change } : clue)));
    }, []),
    remove: useCallback((id: string) => setClues((old) => old.filter((clue) => clue.id !== id)), []),
    shortlist, ranking, rankError,
    retryRank: useCallback(() => setAttempt((count) => count + 1), []),
    question,
    answer: useCallback((names: string[], hours: number | null) => {
      if (!question || !canAdd) return;
      append(question.answer_kind, names, hours);
      skip();
    }, [append, question, skip, canAdd]),
    skip,
    clear: useCallback(() => {
      readStop.current?.abort();
      setNotes("");
      setReading(false);
      setReadError(null);
      setFound(null);
      setDropped(null);
      setClues([]);
      setAsked([]);
    }, []),
  };
}
