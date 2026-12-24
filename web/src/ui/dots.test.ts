import { expect, test } from "vitest";
import { STATIONS } from "../data/testing";
import { FAINTEST, SMALLEST, fitTo, lookOf, looksOf, shareMarks, shiftInside, tagPlace } from "./dots";

test("every station lands inside the box, with north up and east to the right", () => {
  const stations = { lat: [8, 33, 20], lon: [77, 75, 95] };
  const fit = fitTo(stations, { width: 600, height: 400 });
  const [south, north, east] = stations.lat.map((lat, index) => fit(lat, stations.lon[index] ?? 0));
  for (const [x, y] of [south, north, east] as [number, number][]) {
    expect(x).toBeGreaterThanOrEqual(0);
    expect(x).toBeLessThanOrEqual(600);
    expect(y).toBeGreaterThanOrEqual(0);
    expect(y).toBeLessThanOrEqual(400);
  }
  expect(north?.[1]).toBeLessThan(south?.[1] ?? 0);
  expect(east?.[0]).toBeGreaterThan(south?.[0] ?? 0);
});

test("stations on one line do not break the drawing", () => {
  expect(fitTo(STATIONS, { width: 100, height: 100 })(25, 81).every(Number.isFinite)).toBe(true);
});

test("a dot can fade but never disappears", () => {
  for (const weight of [0, 1e-300, 1e-9]) {
    const look = lookOf(weight, 0.9, 0.0001);
    expect(look.alpha).toBeGreaterThanOrEqual(FAINTEST);
    expect(look.radius).toBeGreaterThanOrEqual(SMALLEST);
  }
});

test("more weight is always at least as big and as bright", () => {
  const looks = [0, 0.00001, 0.0001, 0.001, 0.1, 0.5].map((weight) => lookOf(weight, 0.5, 0.0001));
  looks.slice(1).forEach((look, index) => {
    expect(look.radius).toBeGreaterThan(looks[index]?.radius ?? 0);
    expect(look.alpha).toBeGreaterThanOrEqual(looks[index]?.alpha ?? 0);
  });
  expect(looks.at(-1)?.alpha).toBe(1);
});

test("without weights all dots look the same", () => {
  const { radius, alpha } = looksOf(3, undefined);
  expect(new Set(radius).size).toBe(1);
  expect(new Set(alpha).size).toBe(1);
});

test("numbers that would hide each other share one mark, and no number is lost", () => {
  const at = (text: string, x: number, y: number) => ({ key: text, x, y, text });
  const marks = shareMarks([at("4", 300, 40), at("3", 105, 100), at("2", 100, 108), at("1", 100, 100)]);
  expect(marks.map((mark) => [mark.key, mark.text, mark.x])).toEqual([["4", "4", 300], ["1", "1 2 3", 100]]);
});

test("a mark at the edge moves its text inside the plate", () => {
  expect(shiftInside({ key: "a", x: 200, y: 0, text: "1" }, 400)).toBe(0);
  expect(shiftInside({ key: "a", x: 395, y: 0, text: "1 2 3" }, 400)).toBeLessThan(-20);
  expect(shiftInside({ key: "a", x: 2, y: 0, text: "1" }, 400)).toBeGreaterThan(0);
});

test("a name goes above or below its ring when it would touch the edge of the plate", () => {
  expect(tagPlace(380, "Burhanpur", 1135, "left")).toEqual({ side: "left", shift: 0 });
  expect(tagPlace(112, "Burhanpur", 350, "left")).toEqual({ side: "below", shift: 0 });
  expect(tagPlace(20, "Leading: a very long station", 280, "right").side).toBe("above");
  for (const x of [2, 60, 175, 300, 348]) {
    const { side, shift } = tagPlace(x, "Burhanpur", 350, "left");
    const wide = "Burhanpur".length * 9 + 16;
    const start = side === "left" ? x - 20 - wide : side === "right" ? x + 20 : x + shift - wide / 2;
    expect(start).toBeGreaterThanOrEqual(4);
    expect(start + wide).toBeLessThanOrEqual(346);
  }
});
