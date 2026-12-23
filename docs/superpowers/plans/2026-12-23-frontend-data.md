# Frontend data Implementation Plan

**Goal:** Give the pages typed data, page state and clear errors, with no visual decisions.
**Architecture:** `web/src/data/` holds the types of every server answer, one API client, and hooks for the Find, Story and Results pages. State lives in memory only.
**Tech Stack:** Node 22.23.4, npm 10.9.9, TypeScript 7.1.2, React 19.3.1, Vite 8.4.5, Vitest 5.1.2, Testing Library 16.3.3
**Source spec:** docs/superpowers/specs/2026-12-23-sounds-like-home-design.md

Task numbers run on across all five plans, so "Task 9" means the same task everywhere. All code here was written and tested together before it was put in the plan. Copy it as it is.

- These tasks may run alongside the evaluation.
- **For Step 1.5 (frontend-ui plan).** Number the new tasks from 38. Every UI task depends on Task 22, so that no page is built before the AI comparison. The Story page also depends on Tasks 24 and 32, and the Results page on Task 25. `web/index.html`, `web/src/main.tsx`, the router (react-router 8.5.5 was checked) and all markup belong to that plan. The Story and Results pages come first, then Find, then the "ask this next" part of Find. `useResource(getResults)`, `useResource(getExamples)` and `useResource(getHealth)` load the rest. Fonts and other assets must be served locally.
- A clue of kind `guess` comes from the model that reads the notes. Label it as an AI guess, and do not say that it is the model measured on the Results page.

---

### Task 29: Web project, types and API client

**Files:**
- Create: `web/package.json`
- Create: `web/tsconfig.json`
- Create: `web/vite.config.ts`
- Create: `web/src/data/testing.ts`
- Create: `web/src/data/types.ts`
- Create: `web/src/data/api.ts`
- Create: `web/package-lock.json`
- Test: `web/src/data/api.test.ts`

**Depends on:** Task 1
**Effort:** medium
**Provides:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `types from web/src/data/api.ts: ErrorCode, ApiError`, `wasStopped(error: unknown): boolean from web/src/data/api.ts`, `messageOf(error: unknown): string from web/src/data/api.ts`, `rank(clues: Omit<Clue, "quote">[], scope: Scope, asked: QuestionId[] = [], signal?: AbortSignal): Promise<Shortlist> from web/src/data/api.ts`, `getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts`, `getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts`, `getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts`, `getStory(signal?: AbortSignal): Promise<Story> from web/src/data/api.ts`, `getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts`, `readNotes(notes: string, signal?: AbortSignal): Promise<NotesReading> from web/src/data/api.ts`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`
**Requires:** `pyproject.toml`

Sets up the TypeScript project with strict checks, the shape of every server answer, and one function for each address. Every failure becomes an `ApiError` with a message that can be shown as it is.

- No page markup, styling or `index.html` here. Those come from the frontend-ui plan.

From earlier tasks, ready to use:

```text
pyproject.toml
```

- [ ] **Step 1: Set up the project files**

Create `web/package.json`:

```json
{
  "name": "sounds-like-home-web",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc --noEmit && vite build",
    "check": "tsc --noEmit",
    "test": "tsc --noEmit && vitest run"
  },
  "dependencies": {
    "react": "19.3.1",
    "react-dom": "19.3.1"
  },
  "devDependencies": {
    "@testing-library/react": "16.3.3",
    "@types/node": "26.6.12",
    "@types/react": "19.3.4",
    "@types/react-dom": "19.3.0",
    "@vitejs/plugin-react": "6.4.0",
    "jsdom": "31.3.0",
    "typescript": "7.1.2",
    "vite": "8.4.5",
    "vitest": "5.1.2"
  }
}
```

Create `web/tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ES2023",
    "lib": ["ES2023", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "types": ["vite/client", "node"],
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "verbatimModuleSyntax": true,
    "resolveJsonModule": true,
    "skipLibCheck": true,
    "noEmit": true
  },
  "include": ["src", "vite.config.ts"]
}
```

Create `web/vite.config.ts`:

```ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
  build: { outDir: "dist", sourcemap: false },
  test: { environment: "jsdom", include: ["src/**/*.test.{ts,tsx}"] },
});
```

Run: `npm install --no-audit --no-fund`
Expected: `web/package-lock.json` is written. Run this one inside the folder `web`, then go back to the repo folder: `npm --prefix web install` does not work on Windows.

- [ ] **Step 2: Write the failing test**

Create `web/src/data/testing.ts`:

```ts
/** Invented answers for tests, and a stand-in for the server. */

import { vi } from "vitest";
import type { Clue, Place, Shortlist, Stations, Story } from "./types";

export const PLACE: Place = {
  id: 4, name: "Tamsol", sub_district: null, district: "Eastdist", state: "Upland", lat: 25.01, lon: 80.01,
  position: "exact", source: "GeoNames", station_code: null,
};

export const CLUE: Clue = { id: "c1", kind: "name", names: ["Tamsole"], hours: null, quote: "the village is Tamsole" };

export const SHORTLIST: Shortlist = {
  scope: "places", searched: 14, used: ["c1"], unused: [], too_little: null,
  lines: [{
    place: PLACE, share: 0.4, folded: [], folded_count: 0,
    evidence: [{ clue_id: "c1", support: "for", fit: 0.9, text: "“Tamsol” sounds close to “Tamsole”." }],
  }],
  next_question: { id: "town", text: "What was the nearest big town or market called?", answer_kind: "near",
    why: "The leading places have 2 different nearest big towns." },
};

export const STATIONS: Stations = {
  names: ["Tamsol Jn", "Birpat", "Kolvihar"], codes: ["TML", "BPT", "KVR"], lat: [25, 25, 25], lon: [80, 81, 84],
};

export const STORY: Story = {
  station_code: "BPT", searching: "Searching", opening: ["Once"], closing: ["The end"],
  steps: [
    { remembered: "A name", clues: [{ id: "c1", kind: "name", names: ["Birpatt"], hours: null }] },
    { remembered: "A train", clues: [{ id: "c2", kind: "travel", names: ["Kolvihar"], hours: 9 }] },
  ],
  answer: { station: "Birpat", text: "It was Birpat." },
  credit: { text: "Not endorsed.", sources: [] },
};

export interface Sent {
  path: string;
  body: unknown;
}

/** Replace `fetch`. `answers` maps a path to a body, a [status, body] pair, or a function of what was sent. */
export function fakeServer(answers: Record<string, unknown>): Sent[] {
  const sent: Sent[] = [];
  vi.stubGlobal("fetch", async (address: string, options: RequestInit = {}) => {
    const path = address.replace("/api/", "");
    const body: unknown = typeof options.body === "string" ? JSON.parse(options.body) : null;
    sent.push({ path, body });
    await Promise.resolve();
    if (options.signal?.aborted) throw new DOMException("stopped", "AbortError");
    const found = answers[path];
    const answer: unknown = typeof found === "function" ? found(body) : found;
    if (answer instanceof Error) throw answer;
    const [status, content] = Array.isArray(answer) && typeof answer[0] === "number" ? answer : [200, answer];
    return new Response(JSON.stringify(content), { status });
  });
  return sent;
}
```

Create `web/src/data/api.test.ts`:

```ts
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
```

- [ ] **Step 3: Run it to see it fail**

Run: `npm --prefix web test -- src/data/api.test.ts`
Expected: FAIL. The message contains `Cannot find module './types'`.

- [ ] **Step 4: Write `web/src/data/types.ts`**

Create `web/src/data/types.ts`:

```ts
/** The shapes of everything the server sends. They mirror slh/server.py and eval/publish.py. */

export type ClueKind = "name" | "near" | "travel" | "region" | "guess" | "other";
export type Scope = "places" | "stations";
export type QuestionId = "town" | "state" | "train" | "water" | "district";

export interface Clue {
  id: string;
  kind: ClueKind;
  /** Remembered versions of one name. For "travel", the city. */
  names: string[];
  hours: number | null;
  /** The exact words in the notes, or "" for a typed clue. */
  quote: string;
}

export interface Place {
  id: number;
  name: string;
  sub_district: string | null;
  district: string | null;
  state: string | null;
  lat: number | null;
  lon: number | null;
  position: "exact" | "sub-district" | "district" | "unknown";
  source: string;
  station_code: string | null;
}

export interface Evidence {
  clue_id: string;
  support: "for" | "weak" | "against" | "unknown";
  fit: number;
  text: string;
}

export interface FoldedPlace {
  place: Place;
  evidence: Evidence[];
}

export interface Line {
  place: Place;
  /** Share of the total weight, from 0 to 1. Not a probability that this is the right place. */
  share: number;
  evidence: Evidence[];
  /** Nearby places with similar names. At most 12 are sent; folded_count is the full number. */
  folded: FoldedPlace[];
  folded_count: number;
}

export interface NextQuestion {
  id: QuestionId;
  text: string;
  answer_kind: "near" | "region" | "travel";
  why: string;
}

export interface Shortlist {
  scope: Scope;
  searched: number;
  lines: Line[];
  used: string[];
  unused: { clue_id: string; reason: string }[];
  too_little: string | null;
  next_question: NextQuestion | null;
  /** Only for the "stations" scope: one share per station, in the order of Stations. */
  weights?: number[];
}

export interface Stations {
  names: string[];
  codes: string[];
  lat: number[];
  lon: number[];
}

export interface Health {
  ready: boolean;
  ai: boolean;
  max_notes: number;
  daily_limit: number;
}

export interface NotesReading {
  clues: Clue[];
  /** Clues that were left out because their quote is not in the notes. */
  dropped: number;
  left_today: number;
}

export interface Example {
  id: string;
  language: string;
  label: string;
  text: string;
}

export interface Story {
  station_code: string;
  searching: string;
  opening: string[];
  steps: { remembered: string; clues: Omit<Clue, "quote">[] }[];
  answer: { station: string; text: string };
  closing: string[];
  credit: { text: string; sources: { publisher: string; url: string }[] };
}

export type Method = "ranking" | "fuzzy" | "ai";

export interface MethodRanks {
  /** Null when the place is not among the best 2,000, which are the ones that are folded. Then show `unfolded`. */
  folded: number | null;
  unfolded: number | null;
  first: string | null;
}

export interface CaseResult {
  id: string;
  title: string;
  note: string;
  clues: { kind: ClueKind; names: string[]; hours: number | null; text: string | null }[];
  home: { name: string; sub_district: string | null; district: string; state: string; position: string };
  sources: { publisher: string; date: string | null; url: string }[];
  ranks: {
    ranking: MethodRanks;
    fuzzy: MethodRanks;
    ai: { rank: number | null; guesses: number; problem: string | null } | null;
  };
}

export interface GroupTotal {
  method: Method;
  title: string;
  view: "folded" | "unfolded" | "guesses";
  top1: number;
  top10: number;
  top50: number | null;
}

export interface CaseGroup {
  id: "new" | "tuning" | "lion";
  title: string;
  counted: boolean;
  cases: CaseResult[];
  totals: GroupTotal[];
}

export interface SpellingTest {
  id: string;
  title: string;
  note: string;
  count: number;
  methods: { method: "sound" | "fuzzy"; title: string; top1: number; top10: number; top50: number }[];
}

export interface Results {
  made_at: string;
  lock: { commit: string; time: string };
  changes_after_lock: { date: string; text: string }[];
  claim: {
    outcome: "too_few" | "ranking_ahead" | "level" | "ai_ahead";
    text: string;
    ranking: number;
    ai: number;
    cases: number;
  };
  hit_rule: string;
  ai_model: string;
  searched: { stations: number; places: number };
  groups: CaseGroup[];
  lion_stations: { rank: number | null; share: number; first: string; rank_after_each_clue: (number | null)[] };
  spelling_tests: SpellingTest[];
  admissions: string[];
}
```

- [ ] **Step 5: Write `web/src/data/api.ts`**

Create `web/src/data/api.ts`:

```ts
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
```

- [ ] **Step 6: The gate**

Run: `npm --prefix web test -- src/data/api.test.ts`
Expected: PASS

- [ ] **Step 7: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-data): types and API client`

### Task 30: Rules for clues and short texts

**Files:**
- Create: `web/src/data/clues.ts`
- Create: `web/src/data/words.ts`
- Test: `web/src/data/clues.test.ts`
- Test: `web/src/data/words.test.ts`

**Depends on:** Task 29
**Effort:** medium
**Provides:** `cleanNames(names: string[]): string[] from web/src/data/clues.ts`, `whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts`, `readyClues(clues: Clue[]): Clue[] from web/src/data/clues.ts`, `MAX_CLUES = 12 from web/src/data/clues.ts`, `MAX_VERSIONS = 5 from web/src/data/clues.ts`, `TYPED_KINDS: readonly ClueKind[] = ["name", "near", "travel", "region", "other"] from web/src/data/clues.ts`, `shareText(share: number): string from web/src/data/words.ts`, `placeText(place: Place): string from web/src/data/words.ts`, `positionText(place: Place): string | null from web/src/data/words.ts`, `rankOf(weights: number[] | undefined, index: number): number | null from web/src/data/words.ts`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`

Small pure functions: what a clue still needs before it can be ranked, and how to write shares, places and ranks.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
```

- [ ] **Step 1: Write the failing test**

Create `web/src/data/clues.test.ts`:

```ts
import { expect, test } from "vitest";
import { cleanNames, readyClues, whatIsMissing } from "./clues";
import { CLUE } from "./testing";

test("blank and repeated versions of a name are removed", () => {
  expect(cleanNames([" Tamsole ", "", "Tamsole", "Tamsal"])).toEqual(["Tamsole", "Tamsal"]);
  expect(cleanNames(["a", "b", "c", "d", "e", "f"])).toHaveLength(5);
});

test.each([
  [{ names: [" "] }, "Add a name."],
  [{ kind: "travel" as const, names: [""] }, "Add the city."],
  [{ kind: "travel" as const }, "Add how many hours it took."],
  [{ kind: "near" as const, hours: 0 }, "Hours must be between 0 and 200."],
  [{ kind: "near" as const, hours: Number.NaN }, "Hours must be between 0 and 200."],
  [{ kind: "near" as const, hours: 1.5 }, null],
  [{ kind: "other" as const, names: [] }, null],
])("says what is missing from %o", (change, expected) => {
  expect(whatIsMissing({ ...CLUE, ...change })).toBe(expected);
});

test("only complete clues that can be scored are sent", () => {
  const clues = [CLUE, { ...CLUE, id: "t1", names: [""] }, { ...CLUE, id: "c2", kind: "other" as const, names: [] }];
  expect(readyClues(clues).map((clue) => clue.id)).toEqual(["c1"]);
});
```

Create `web/src/data/words.test.ts`:

```ts
import { expect, test } from "vitest";
import { PLACE } from "./testing";
import { placeText, positionText, rankOf, shareText } from "./words";

test("shares are whole percentages and a small share is never shown as nothing", () => {
  expect([0.414, 0.996, 0.004, 0].map(shareText)).toEqual(["41%", "100%", "under 1%", "0%"]);
});

test("places are written with what is known", () => {
  expect(placeText(PLACE)).toBe("Tamsol, Eastdist, Upland");
  expect(placeText({ ...PLACE, district: null })).toBe("Tamsol, Upland");
  expect(positionText(PLACE)).toBeNull();
  expect(positionText({ ...PLACE, position: "unknown" })).toBe("Position not known.");
});

test("the rank counts the stations ahead, in the server's order when weights are equal", () => {
  expect(rankOf([0.1, 0.5, 0.3, 0.1], 0)).toBe(3);
  expect(rankOf([0.1, 0.5, 0.3, 0.1], 3)).toBe(4);
  expect(rankOf([0.1, 0.5], 1)).toBe(1);
  expect(rankOf(undefined, 0)).toBeNull();
  expect(rankOf([0.1], 7)).toBeNull();
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/data/clues.test.ts src/data/words.test.ts`
Expected: FAIL. The message contains `Cannot find module './clues'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/data/clues.ts`**

Create `web/src/data/clues.ts`:

```ts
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
```

- [ ] **Step 4: Write `web/src/data/words.ts`**

Create `web/src/data/words.ts`:

```ts
/** Turn numbers and places into short text. */

import type { Place } from "./types";

/** A share of the total weight, such as "41%". */
export function shareText(share: number): string {
  if (share > 0 && share < 0.01) return "under 1%";
  return `${Math.round(share * 100)}%`;
}

/** "Rampura, Bareilly, Uttar Pradesh" */
export function placeText(place: Place): string {
  return [place.name, place.district, place.state].filter((part) => part !== null && part !== "").join(", ");
}

/** A warning when the map position is rough, or null when it is exact. */
export function positionText(place: Place): string | null {
  switch (place.position) {
    case "exact":
      return null;
    case "sub-district":
      return "Position known only to its sub-district.";
    case "district":
      return "Position known only to its district.";
    case "unknown":
      return "Position not known.";
  }
}

/** The rank of one station: 1 is the best. Equal weights keep the server's order. Null when there are no weights yet. */
export function rankOf(weights: number[] | undefined, index: number): number | null {
  const own = weights?.[index];
  if (weights === undefined || own === undefined) return null;
  return 1 + weights.filter((weight, other) => weight > own || (weight === own && other < index)).length;
}
```

- [ ] **Step 5: The gate**

Run: `npm --prefix web test -- src/data/clues.test.ts src/data/words.test.ts`
Expected: PASS

- [ ] **Step 6: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-data): clue rules and short texts`

### Task 31: State of the Find page

**Files:**
- Create: `web/src/data/useResource.ts`
- Create: `web/src/data/useFind.ts`
- Test: `web/src/data/useFind.test.tsx`

**Depends on:** Task 29, Task 30
**Effort:** high
**Provides:** `types from web/src/data/useResource.ts: Resource`, `useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts`, `types from web/src/data/useFind.ts: Find`, `useFind(): Find from web/src/data/useFind.ts`, `WAIT_MS = 300 from web/src/data/useFind.ts`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `types from web/src/data/api.ts: ErrorCode, ApiError`, `wasStopped(error: unknown): boolean from web/src/data/api.ts`, `messageOf(error: unknown): string from web/src/data/api.ts`, `rank(clues: Omit<Clue, "quote">[], scope: Scope, asked: QuestionId[] = [], signal?: AbortSignal): Promise<Shortlist> from web/src/data/api.ts`, `getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts`, `getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts`, `getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts`, `getStory(signal?: AbortSignal): Promise<Story> from web/src/data/api.ts`, `getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts`, `readNotes(notes: string, signal?: AbortSignal): Promise<NotesReading> from web/src/data/api.ts`, `cleanNames(names: string[]): string[] from web/src/data/clues.ts`, `whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts`, `readyClues(clues: Clue[]): Clue[] from web/src/data/clues.ts`, `MAX_CLUES = 12 from web/src/data/clues.ts`, `MAX_VERSIONS = 5 from web/src/data/clues.ts`, `TYPED_KINDS: readonly ClueKind[] = ["name", "near", "travel", "region", "other"] from web/src/data/clues.ts`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`

`useResource` loads one thing when a page opens. `useFind` holds the notes, clues, shortlist and next question. It ranks again shortly after a change and drops answers that are out of date.

- Nothing may be written to browser storage, cookies or the address bar. A test guards this.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
types from web/src/data/api.ts: ErrorCode, ApiError
wasStopped(error: unknown): boolean from web/src/data/api.ts
messageOf(error: unknown): string from web/src/data/api.ts
rank(clues: Omit<Clue, "quote">[], scope: Scope, asked: QuestionId[] = [], signal?: AbortSignal): Promise<Shortlist> from web/src/data/api.ts
getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts
getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts
getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts
getStory(signal?: AbortSignal): Promise<Story> from web/src/data/api.ts
getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts
readNotes(notes: string, signal?: AbortSignal): Promise<NotesReading> from web/src/data/api.ts
cleanNames(names: string[]): string[] from web/src/data/clues.ts
whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts
readyClues(clues: Clue[]): Clue[] from web/src/data/clues.ts
MAX_CLUES = 12 from web/src/data/clues.ts
MAX_VERSIONS = 5 from web/src/data/clues.ts
TYPED_KINDS: readonly ClueKind[] = ["name", "near", "travel", "region", "other"] from web/src/data/clues.ts
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
```

- [ ] **Step 1: Write the failing test**

Create `web/src/data/useFind.test.tsx`:

```tsx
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
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/data/useFind.test.tsx`
Expected: FAIL. The message contains `Cannot find module './useFind'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/data/useResource.ts`**

Create `web/src/data/useResource.ts`:

```ts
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
```

- [ ] **Step 4: Write `web/src/data/useFind.ts`**

Create `web/src/data/useFind.ts`:

```ts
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
```

- [ ] **Step 5: The gate**

Run: `npm --prefix web test -- src/data/useFind.test.tsx`
Expected: PASS

- [ ] **Step 6: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-data): state of the Find page`

### Task 32: State of the Story page

**Files:**
- Create: `web/src/data/useStory.ts`
- Test: `web/src/data/useStory.test.tsx`

**Depends on:** Task 29, Task 30, Task 31
**Effort:** medium
**Provides:** `types from web/src/data/useStory.ts: StoryState`, `useStory(): StoryState from web/src/data/useStory.ts`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `types from web/src/data/api.ts: ErrorCode, ApiError`, `wasStopped(error: unknown): boolean from web/src/data/api.ts`, `messageOf(error: unknown): string from web/src/data/api.ts`, `rank(clues: Omit<Clue, "quote">[], scope: Scope, asked: QuestionId[] = [], signal?: AbortSignal): Promise<Shortlist> from web/src/data/api.ts`, `getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts`, `getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts`, `getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts`, `getStory(signal?: AbortSignal): Promise<Story> from web/src/data/api.ts`, `getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts`, `readNotes(notes: string, signal?: AbortSignal): Promise<NotesReading> from web/src/data/api.ts`, `types from web/src/data/useResource.ts: Resource`, `useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts`, `shareText(share: number): string from web/src/data/words.ts`, `placeText(place: Place): string from web/src/data/words.ts`, `positionText(place: Place): string | null from web/src/data/words.ts`, `rankOf(weights: number[] | undefined, index: number): number | null from web/src/data/words.ts`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`

Adds one clue at a time and asks the server for a new ranking of all stations after each. The rank shown is worked out from the weights that came back, so the page can never show a prepared result.

- Test only with the invented story in `testing.ts`. Do not run the real story before the Lion case has been run in the evaluation.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
types from web/src/data/api.ts: ErrorCode, ApiError
wasStopped(error: unknown): boolean from web/src/data/api.ts
messageOf(error: unknown): string from web/src/data/api.ts
rank(clues: Omit<Clue, "quote">[], scope: Scope, asked: QuestionId[] = [], signal?: AbortSignal): Promise<Shortlist> from web/src/data/api.ts
getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts
getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts
getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts
getStory(signal?: AbortSignal): Promise<Story> from web/src/data/api.ts
getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts
readNotes(notes: string, signal?: AbortSignal): Promise<NotesReading> from web/src/data/api.ts
types from web/src/data/useResource.ts: Resource
useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts
shareText(share: number): string from web/src/data/words.ts
placeText(place: Place): string from web/src/data/words.ts
positionText(place: Place): string | null from web/src/data/words.ts
rankOf(weights: number[] | undefined, index: number): number | null from web/src/data/words.ts
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
```

- [ ] **Step 1: Write the failing test**

Create `web/src/data/useStory.test.tsx`:

```tsx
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
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/data/useStory.test.tsx`
Expected: FAIL. The message contains `Cannot find module './useStory'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/data/useStory.ts`**

Create `web/src/data/useStory.ts`:

```ts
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
```

- [ ] **Step 4: The gate**

Run: `npm --prefix web test -- src/data/useStory.test.tsx`
Expected: PASS

- [ ] **Step 5: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-data): state of the Story page`

### Task 33: Check that page types match the server

**Files:**
- Test: `tests/test_contract.py`

**Depends on:** Task 8, Task 18, Task 26, Task 27, Task 29
**Effort:** medium
**Requires:** `eval.publish.build() -> dict`, `class slh.quota.MemoryCounter() with .add(day: str) -> int`, `class slh.quota.Quota(counter: MemoryCounter | UpstashCounter, limit: int = DAILY_LIMIT, day: Callable[[], str] = today) with .take() -> int`, `class slh.server.Holder(load = Engine.load, wait: float = 25.0) with .start() -> threading.Thread; .get() -> Engine`, `slh.server.create_app(holder: Holder, client: Adaption, quota: Quota, pages: Path = PAGES, results: Path = RESULTS, ai_settings: Path = FOLDER / 'ai.json') -> FastAPI`, `tests.small.engine()`, `tests.test_publish.results(tmp_path, monkeypatch)`, `tests.test_server.FOUND`, `class tests.test_server.FakeAI(*answers) with .ask(*arguments)`, `tests.test_server.NAME = {'id': 'c1', 'kind': 'name', 'names': ['Tamsole'], 'hours': None}`, `tests.test_server.NOTES = 'Zebedee says the village is Tamsole, near Birpat.'`, `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `eval/publish.py`

Compares the keys in `web/src/data/types.ts` with what the server and the results file really hold. The gate runs the whole Python test suite, which takes about 20 seconds.

From earlier tasks, ready to use:

```text
eval.publish.build() -> dict
class slh.quota.MemoryCounter() with .add(day: str) -> int
class slh.quota.Quota(counter: MemoryCounter | UpstashCounter, limit: int = DAILY_LIMIT, day: Callable[[], str] = today) with .take() -> int
class slh.server.Holder(load = Engine.load, wait: float = 25.0) with .start() -> threading.Thread; .get() -> Engine
slh.server.create_app(holder: Holder, client: Adaption, quota: Quota, pages: Path = PAGES, results: Path = RESULTS, ai_settings: Path = FOLDER / 'ai.json') -> FastAPI
tests.small.engine()
tests.test_publish.results(tmp_path, monkeypatch)
tests.test_server.FOUND
class tests.test_server.FakeAI(*answers) with .ask(*arguments)
tests.test_server.NAME = {'id': 'c1', 'kind': 'name', 'names': ['Tamsole'], 'hours': None}
tests.test_server.NOTES = 'Zebedee says the village is Tamsole, near Birpat.'
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
eval/publish.py
```

- [ ] **Step 1: Write the failing test**

Create `tests/test_contract.py`:

```python
"""The page types in web/src/data/types.ts must have exactly the keys that the server sends."""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from eval import publish
from slh.quota import MemoryCounter, Quota
from slh.server import Holder, create_app
from tests import small
from tests.test_publish import results  # noqa: F401  (a fixture with invented results)
from tests.test_server import FOUND, NAME, NOTES, FakeAI

TYPES = (Path(__file__).resolve().parent.parent / "web/src/data/types.ts").read_text(encoding="utf-8")


def keys(interface: str) -> set[str]:
    """The top-level keys of one exported interface, without the optional ones."""
    body = re.search(rf"export interface {interface} \{{\n(.*?)\n\}}", TYPES, re.S)
    assert body, f"no interface called {interface}"
    return set(re.findall(r"^  (\w+):", body.group(1), re.M))


@pytest.fixture(scope="module")
def client():
    folder = Path(__file__).resolve().parent
    app = create_app(Holder(small.engine), FakeAI(FOUND), Quota(MemoryCounter()), results=folder / "none.json",
                     ai_settings=folder / "none.json")
    return TestClient(app)


def test_the_shortlist_matches_the_page_types(client):
    body = client.post("/api/rank", json={"clues": [{**NAME, "names": ["Nilgaon"]}]}).json()
    assert set(body) == keys("Shortlist")
    line = body["lines"][0]
    assert set(line) == keys("Line") and set(line["place"]) == keys("Place")
    assert set(line["evidence"][0]) == keys("Evidence")
    assert set(body["next_question"]) == keys("NextQuestion")
    folded = [place for line in body["lines"] for place in line["folded"]]
    assert folded and set(folded[0]) == keys("FoldedPlace")
    assert set(client.post("/api/rank", json={"clues": [NAME], "scope": "stations"}).json()) == keys("Shortlist") | {"weights"}


def test_the_other_answers_match_the_page_types(client):
    assert set(client.get("/api/stations").json()) == keys("Stations")
    assert set(client.get("/api/health").json()) == keys("Health")
    assert set(client.get("/api/story").json()) == keys("Story")
    assert set(client.get("/api/examples").json()[0]) == keys("Example")
    read = client.post("/api/read-notes", json={"notes": NOTES}).json()
    assert set(read) == keys("NotesReading") and set(read["clues"][0]) == keys("Clue")


def test_the_results_match_the_page_types(results):  # noqa: F811
    body = json.loads(json.dumps(publish.build()))
    assert set(body) == keys("Results")
    group = body["groups"][0]
    assert set(group) == keys("CaseGroup") and set(group["cases"][0]) == keys("CaseResult")
    assert set(group["cases"][0]["ranks"]["ranking"]) == keys("MethodRanks")
    assert set(group["totals"][0]) == keys("GroupTotal")
    assert set(body["spelling_tests"][0]) == keys("SpellingTest")
```

- [ ] **Step 2: Check that the test can fail**

This test describes code that already exists. In `web/src/data/types.ts`, inside `interface Line`, change `share: number;` to `shares: number;` for a moment.

Run: `uv run python -X utf8 -m pytest tests/test_contract.py`
Expected: FAIL. The message shows the key `share`.

Then put `share: number;` back, exactly as it was.

- [ ] **Step 3: The gate**

Run: `uv run python -X utf8 -m pytest`
Expected: PASS

- [ ] **Step 4: Commit (the kernel does this; no agent runs git)**

Message: `test: page types match what the server sends`
