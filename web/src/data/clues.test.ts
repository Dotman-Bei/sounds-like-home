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
