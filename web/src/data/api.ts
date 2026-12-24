/** Every call to the server. Notes and clues are sent in the request body only, never in an address. */

import type { Clue, Example, Health, NotesReading, QuestionId, Results, Scope, Shortlist, Stations, Story } from "./types";

export type ErrorCode =
  | "invalid" | "too_long" | "daily_limit" | "ai_unavailable" | "loading" | "no_results" | "not_found" | "server"
  | "offline";

export class ApiError extends Error {
  readonly code: ErrorCode;

  constructor(code: ErrorCode, message: string) {
    super(message);
    this.name = "ApiError";
    this.code = code;
  }
}

const OFFLINE = "The server cannot be reached. Check that it is running, then try again.";
const BROKEN = "The server sent an answer that this page cannot read. Try again.";

/** True when a request was stopped on purpose because a newer one replaced it. */
export function wasStopped(error: unknown): boolean {
  return typeof error === "object" && error !== null && "name" in error && error.name === "AbortError";
}

export function messageOf(error: unknown): string {
  return error instanceof ApiError ? error.message : BROKEN;
}

function readError(body: unknown): ApiError {
  if (typeof body === "object" && body !== null && "error" in body) {
    const error = body.error;
    if (typeof error === "object" && error !== null && "code" in error && "message" in error) {
      return new ApiError(error.code as ErrorCode, String(error.message));
    }
  }
  return new ApiError("server", BROKEN);
}

async function call<T>(path: string, signal?: AbortSignal, body?: object): Promise<T> {
  let reply: Response;
  try {
    reply = await fetch(`/api/${path}`, {
      method: body ? "POST" : "GET",
      signal: signal ?? null,
      ...(body && { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }),
    });
  } catch (error) {
    if (wasStopped(error)) throw error;
    throw new ApiError("offline", OFFLINE);
  }
  let answer: unknown;
  try {
    answer = await reply.json();
  } catch (error) {
    if (wasStopped(error)) throw error;
    throw new ApiError("server", BROKEN);
  }
  if (!reply.ok) throw readError(answer);
  return answer as T;
}

export const getHealth = (signal?: AbortSignal) => call<Health>("health", signal);
export const getStations = (signal?: AbortSignal) => call<Stations>("stations", signal);
export const getExamples = (signal?: AbortSignal) => call<Example[]>("examples", signal);
export const getStory = (signal?: AbortSignal) => call<Story>("story", signal);
export const getResults = (signal?: AbortSignal) => call<Results>("results", signal);
export const readNotes = (notes: string, signal?: AbortSignal) => call<NotesReading>("read-notes", signal, { notes });

export function rank(
  clues: Omit<Clue, "quote">[], scope: Scope, asked: QuestionId[] = [], signal?: AbortSignal,
): Promise<Shortlist> {
  const sent = clues.map(({ id, kind, names, hours }) => ({ id, kind, names, hours }));
  return call<Shortlist>("rank", signal, { clues: sent, scope, asked });
}
