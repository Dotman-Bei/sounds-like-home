/** Rules for clues that the page needs before it asks the server. */

import type { Clue, ClueKind } from "./types";

export const MAX_CLUES = 12;
export const MAX_VERSIONS = 5;
export const TYPED_KINDS: readonly ClueKind[] = ["name", "near", "travel", "region", "other"];

/** The versions of a name, without blanks or repeats. */
export function cleanNames(names: string[]): string[] {
  const kept = names.map((name) => name.trim().slice(0, 120)).filter((name) => name !== "");
  return [...new Set(kept)].slice(0, MAX_VERSIONS);
}

/** What is still missing from a clue, or null when it can be ranked. */
export function whatIsMissing(clue: Clue): string | null {
  if (clue.kind === "other") return null;
  if (cleanNames(clue.names).length === 0) return clue.kind === "travel" ? "Add the city." : "Add a name.";
  if (clue.kind === "travel" && clue.hours === null) return "Add how many hours it took.";
  if (clue.hours !== null && !(clue.hours > 0 && clue.hours <= 200)) return "Hours must be between 0 and 200.";
  return null;
}

/** The clues that are complete enough to send. "other" clues are shown but never scored. */
export function readyClues(clues: Clue[]): Clue[] {
  return clues.filter((clue) => clue.kind !== "other" && whatIsMissing(clue) === null)
    .map((clue) => ({ ...clue, names: cleanNames(clue.names) }));
}
