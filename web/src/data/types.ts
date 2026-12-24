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
