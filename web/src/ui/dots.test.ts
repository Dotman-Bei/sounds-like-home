import { expect, test } from "vitest";
import { STATIONS } from "../data/testing";
import { FAINTEST, SMALLEST, fitTo, lookOf, looksOf } from "./dots";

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
