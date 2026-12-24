import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";

const read = (path: string) => readFileSync(path, "utf-8");
const tokens = read("src/ui/tokens.css");

function colour(name: string): number[] {
  const hex = new RegExp(`--${name}: #([0-9a-f]{6});`).exec(tokens)?.[1];
  if (!hex) throw new Error(`no colour called ${name}`);
  return [0, 2, 4].map((at) => parseInt(hex.slice(at, at + 2), 16) / 255);
}

function light(name: string): number {
  const [red = 0, green = 0, blue = 0] = colour(name).map((part) => (part <= 0.04045 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4));
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

function contrast(one: string, two: string): number {
  const [high = 0, low = 0] = [light(one), light(two)].sort((a, b) => b - a);
  return (high + 0.05) / (low + 0.05);
}

test.each([
  ["ink", "paper"], ["quiet", "paper"], ["problem", "paper"], ["paper", "red"], ["paper", "ink"], ["ink", "lime"],
  ["ink", "pink"], ["ink", "lilac"], ["ink", "blue"], ["ink", "sage"], ["ink", "amber"],
])("%s can be read on %s", (text, ground) => {
  expect(contrast(text, ground)).toBeGreaterThanOrEqual(4.5);
});

test("nothing is loaded from another website, so the pages work without internet", () => {
  const styles = (readdirSync("src", { recursive: true }) as string[]).filter((file) => file.endsWith(".css"));
  expect(styles.length).toBeGreaterThan(1);
  for (const file of styles) expect(read(join("src", file)), file).not.toMatch(/https?:|\/\/fonts/);
});
