/** Where each station's dot goes and how strong it looks. No drawing happens here. */

import type { Stations } from "../data/types";

export interface Box {
  width: number;
  height: number;
}

/** Turns a latitude and longitude into a point in the box. North is up and distances keep their shape. */
export type Fit = (lat: number, lon: number) => [x: number, y: number];

const EDGE = 0.05; // the part of the box that stays empty on each side

export function fitTo(stations: Pick<Stations, "lat" | "lon">, box: Box): Fit {
  let [south, north, west, east] = [Infinity, -Infinity, Infinity, -Infinity];
  for (const lat of stations.lat) [south, north] = [Math.min(south, lat), Math.max(north, lat)];
  for (const lon of stations.lon) [west, east] = [Math.min(west, lon), Math.max(east, lon)];
  const squeeze = Math.cos(((south + north) / 2) * (Math.PI / 180));
  const wide = Math.max((east - west) * squeeze, 0.01);
  const tall = Math.max(north - south, 0.01);
  const scale = Math.min((box.width * (1 - 2 * EDGE)) / wide, (box.height * (1 - 2 * EDGE)) / tall);
  const left = (box.width - wide * scale) / 2;
  const top = (box.height - tall * scale) / 2;
  return (lat, lon) => [left + (lon - west) * squeeze * scale, top + (north - lat) * scale];
}

export interface Look {
  /** In thousandths of the shorter side of the box. */
  radius: number;
  /** From 0 to 1. Never 0: a dot can fade, but it can never disappear. */
  alpha: number;
}

export const FAINTEST = 0.34;
export const SMALLEST = 1.3;
const PLAIN: Look = { radius: 1.7, alpha: 0.85 };

/** How a dot looks for its share of the weight. `best` is the largest share, `mean` the average one. */
export function lookOf(weight: number | undefined, best: number, mean: number): Look {
  if (weight === undefined || best <= 0) return PLAIN;
  const low = mean / 100; // a hundredth of the average share is as faint as a dot gets
  const bright = weight <= low || best <= low ? 0 : Math.min(1, Math.log(weight / low) / Math.log(best / low));
  return {
    radius: SMALLEST + 8 * Math.sqrt(Math.max(0, weight) / best),
    alpha: FAINTEST + (1 - FAINTEST) * bright ** 2,
  };
}

/** The look of every station, as flat arrays that are quick to draw and to blend. */
export function looksOf(count: number, weights: number[] | undefined): { radius: Float32Array; alpha: Float32Array } {
  let [best, sum] = [0, 0];
  for (const weight of weights ?? []) [best, sum] = [Math.max(best, weight), sum + weight];
  const radius = new Float32Array(count);
  const alpha = new Float32Array(count);
  for (let index = 0; index < count; index += 1) {
    const look = lookOf(weights?.[index], best, sum / count);
    radius[index] = look.radius;
    alpha[index] = look.alpha;
  }
  return { radius, alpha };
}

export interface Mark {
  key: string;
  x: number;
  y: number;
  text: string;
}

const REACH = 20; // two discs closer than this, in pixels, would hide each other

/** Numbers that would hide each other share one mark, such as "1 2", at the point of the lowest number.
 * The list runs from the last number to the first, before and after, so that the first is drawn on top. */
export function shareMarks(marks: Mark[]): Mark[] {
  const shared: Mark[] = [];
  for (const mark of [...marks].reverse()) {
    const near = shared.find((other) => Math.hypot(other.x - mark.x, other.y - mark.y) < REACH);
    if (near) near.text += ` ${mark.text}`;
    else shared.push({ ...mark });
  }
  return shared.reverse();
}

/** How far a mark's text moves sideways, so that it stays inside the plate. */
export function shiftInside({ x, text }: Mark, width: number): number {
  const half = Math.max(12, text.length * 3.9 + 6) + 6;
  return width < 2 * half ? 0 : Math.min(Math.max(x, half), width - half) - x;
}

/** Where a ring's name goes: beside the ring when there is room. If not, a name meant for the left goes below the ring
 * and one meant for the right goes above it, so that two names move apart. `shift` keeps such a name inside the plate. */
export function tagPlace(x: number, text: string, width: number, wanted: "left" | "right"): { side: "left" | "right" | "above" | "below"; shift: number } {
  const side = x > width * 0.72 ? "left" : x < width * 0.28 ? "right" : wanted;
  const wide = text.length * 9 + 16; // one letter of a label is just under 9 pixels wide
  const end = side === "left" ? x - 20 - wide : width - (x + 20 + wide);
  if (end >= 4) return { side, shift: 0 };
  const half = wide / 2 + 10;
  return { side: wanted === "left" ? "below" : "above", shift: width < 2 * half ? width / 2 - x : Math.min(Math.max(x, half), width - half) - x };
}
