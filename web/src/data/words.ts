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
