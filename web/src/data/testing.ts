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
