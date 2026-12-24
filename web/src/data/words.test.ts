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
