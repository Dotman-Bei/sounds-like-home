# Frontend UI Implementation Plan

**Goal:** Build the Story, Results, Find and About pages in the look of the chosen reference, with every safety rule visible.
**Architecture:** `web/src/ui/` holds the tokens, the frame and the field of station dots. `web/src/pages/` holds one file per page, on top of the hooks in `web/src/data/`. Plain CSS with variables, no component library.
**Tech Stack:** Node 22.23.4, npm 10.9.9, TypeScript 7.1.2, React 19.3.1, react-router 8.5.5, Vite 8.4.5, Vitest 5.1.2, Newsreader 5.3.1 and Courier Prime 5.3.1 (Fontsource), Playwright 1.66.0 (run through uv)
**Source spec:** docs/superpowers/specs/2026-12-23-sounds-like-home-design.md

Visual source for the whole plan: `docs/design/frontend-reference.md`. Task numbers run on across all plans. All code here was built and tested together, on invented data, before it was put in the plan. Copy it as it is.

- **No task here starts before Task 22**, the AI comparison. The Story also waits for Task 24, and the Results page for Task 25.
- Tasks 41, 42 and 44 each add a line to `web/src/routes.ts`, so they run one after the other: Story, Results, Find, then "ask this next".
- **Tasks 36 and 37 (README and full deploy) come after Task 46.** Their own plan says so in words, because it was written before these tasks had numbers.
- If time runs short and "ask this next" is cut, skip Task 45. Only Task 46 names it, and Task 46 also works without it.
- The app builds the pages only when `web/dist` is missing. After any change to a page, run `npm --prefix web run build`.

---

### Task 38: Design tokens, fonts and shared styles

**Files:**
- Create: `web/src/ui/tokens.css`
- Create: `web/src/ui/base.css`
- Modify: `web/package.json`
- Modify: `web/package-lock.json`
- Test: `web/src/ui/tokens.test.ts`

**Depends on:** Task 22, Task 29
**Effort:** low
**Provides:** `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `npm packages react-router 8.5.5, @fontsource-variable/newsreader 5.3.1 and @fontsource/courier-prime 5.3.1`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

Turns the recorded colours, fonts and sizes into CSS variables, and adds the styles that every page shares. A test checks that all text can be read on its background and that no style loads anything from another website.

- The fonts come from npm and are served by the app, because the Story must work without internet.
- No other colour, font size or corner may be added in later tasks. They use these variables.

- [ ] **Step 1: Write the failing test**

Create `web/src/ui/tokens.test.ts`:

```ts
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
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/ui/tokens.test.ts`
Expected: FAIL. The message contains `no such file or directory`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Add the router and the fonts**

Run this inside the folder `web`, then go back to the repo folder:

Run: `npm install --save-exact --no-audit --no-fund react-router@8.5.5 @fontsource-variable/newsreader@5.3.1 @fontsource/courier-prime@5.3.1`
Expected: `web/package.json` and `web/package-lock.json` are changed.

The `dependencies` in `web/package.json` are now exactly:

```json
  "dependencies": {
    "@fontsource-variable/newsreader": "5.3.1",
    "@fontsource/courier-prime": "5.3.1",
    "react": "19.3.1",
    "react-dom": "19.3.1",
    "react-router": "8.5.5"
  }
```

- [ ] **Step 4: Write `web/src/ui/tokens.css`**

Create `web/src/ui/tokens.css`:

```css
/* Every colour, font and size of the pages. The values come from docs/design/frontend-reference.md. */
:root {
  --paper: #ffffff;
  --ink: #000000;
  --quiet: #6b6b6b;
  --line: rgb(0 0 0 / 0.09);
  --field: rgb(0 0 0 / 0.5);
  --problem: #c40000;

  --red: #ee0000;
  --aubergine: #49252d;
  --pink: #ff99bb;
  --lime: #beff00;
  --blue: #a8d8fa;
  --sage: #ebefe2;
  --amber: #ffda8f;
  --lilac: #c3adf5;
  --grey: #ededed;

  --serif: "Newsreader Variable", "Nirmala UI", "Noto Serif", Georgia, serif;
  --type: "Courier Prime", "Courier New", monospace;

  --head: 32px;
  --title: 24px;
  --body: 18px;
  --small: 15px;
  --label: 14px;

  --page: 1280px;
  --edge: 80px;
  --gap: 40px;
  --band: 80px;
  --bar: 74px;
  --radius: 8px;
  --quick: 0.18s ease-out;
}

@media (max-width: 1100px) {
  :root { --edge: 40px; }
}

@media (max-width: 700px) {
  :root { --edge: 20px; --gap: 28px; --band: 56px; --bar: 60px; }
}
```

- [ ] **Step 5: Write `web/src/ui/base.css`**

Create `web/src/ui/base.css`:

```css
/* The parts that every page shares: type, links, the bar, sections, plates, captions and ruled lists. */
*, *::before, *::after { box-sizing: border-box; }
html { scroll-padding-top: calc(var(--bar) + 20px); -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 400 var(--body) / 1.5 var(--serif); font-optical-sizing: auto; text-rendering: optimizeLegibility; }
h1, h2, h3, p, ul, ol, dl, dd, figure { margin: 0; padding: 0; }
h1, h2, h3 { font-weight: 400; text-wrap: balance; }
ul, ol { list-style: none; }
p { text-wrap: pretty; }
a { color: inherit; text-decoration-thickness: 1px; text-underline-offset: 3px; }
button, input, select, textarea { font: inherit; color: inherit; border-radius: 0; }
:focus-visible { outline: 2px solid var(--ink); outline-offset: 4px; border-radius: 2px; }
main:focus { outline: none; }

.label { font: 400 var(--label) / 1.3 var(--type); letter-spacing: 0.04em; text-transform: uppercase; }
.quiet { color: var(--quiet); }
.small { font-size: var(--small); }
.problem { color: var(--problem); }
.hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }

/* Actions are underlined typewriter words. The one main action of a page part is a black block. */
.action { padding: 0 0 2px; border: 0; border-bottom: 1px solid currentcolor; background: none; font: 400 var(--label) / 1.3 var(--type); letter-spacing: 0.04em; text-transform: uppercase; text-decoration: none; cursor: pointer; transition: opacity var(--quick); }
.action:hover { opacity: 0.5; }
.action[disabled], .action[aria-disabled="true"] { opacity: 0.45; cursor: default; }
.action-main { padding: 14px 22px 12px; border: 0; border-radius: var(--radius); background: var(--ink); color: var(--paper); }
.action-main:hover { opacity: 0.8; }
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: 14px 20px; }

.skip { position: absolute; left: var(--edge); top: -60px; z-index: 3; padding: 10px 14px; background: var(--paper); }
.skip:focus { top: 14px; }
.bar { position: sticky; top: 0; z-index: 2; background: var(--paper); }
.bar-in { display: flex; justify-content: space-between; align-items: center; gap: 20px; height: var(--bar); padding: 0 var(--edge); }
.bar a { text-decoration: none; transition: opacity var(--quick); }
.bar a:hover { opacity: 0.5; }
.bar nav { display: flex; gap: 20px; }
.bar nav a[aria-current] { box-shadow: 0 2px 0 -1px var(--ink); }

.page { max-width: calc(var(--page) + 2 * var(--edge)); margin: 0 auto; padding: 0 var(--edge); }
.intro { max-width: 34em; margin: 0 auto; padding: 76px 0 var(--band); text-align: center; }
.intro .mark { display: block; width: 28px; height: 28px; margin: 0 auto 16px; }
.intro h1 { font-size: var(--title); line-height: 1.3; }
.intro .actions { justify-content: center; margin-top: 18px; }
.section { padding: 20px 0 var(--band); border-top: 1px solid var(--line); }
.section > h2 { margin-bottom: 44px; font-size: var(--head); line-height: 1.1; }

/* A coloured plate, and a plate with its caption beside it. */
.plate { position: relative; overflow: hidden; border-radius: var(--radius); background: var(--grey); }
.feature { display: grid; grid-template-columns: 2fr 1fr; gap: var(--gap); align-items: center; }
.halves { display: grid; grid-template-columns: 1fr 1fr; gap: var(--gap); align-items: start; }
.caption > * + * { margin-top: 18px; }
.caption .over { color: var(--quiet); font-size: var(--title); line-height: 1.25; }
.caption .over + * { margin-top: 0; }
.caption h2, .caption h3 { font-size: var(--title); line-height: 1.25; }

/* Ruled lists: the thing on the left, a typewriter note on the right. */
.ruled > li, .ruled > div { display: flex; justify-content: space-between; align-items: baseline; gap: 20px; padding: 8px 0; border-top: 1px solid var(--line); }
.ruled .label { flex: none; text-align: right; }
.group > .label:first-child { margin-bottom: 14px; color: var(--quiet); }
.group + .group { margin-top: 64px; }
.halves > .group { margin-top: 0; }
.group p + p { margin-top: 14px; }

.foot { max-width: calc(var(--page) + 2 * var(--edge)); margin: 0 auto; padding: 0 var(--edge) 40px; }
.foot > div { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 20px; padding-top: 20px; border-top: 1px solid var(--line); color: var(--quiet); }

@media (max-width: 1000px) {
  .feature, .halves { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 700px) {
  .intro { padding-top: 40px; }
  .bar-in, .bar nav { gap: 12px; }
  .bar .label { font-size: 13px; letter-spacing: 0; }
  .bar-in > .label { min-width: 7em; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; scroll-behavior: auto !important; }
}
```

- [ ] **Step 6: The gate**

Run: `npm --prefix web test -- src/ui/tokens.test.ts`
Expected: PASS

- [ ] **Step 7: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): design tokens, fonts and shared styles`

### Task 39: Page frame, router and the About page

**Files:**
- Create: `web/index.html`
- Create: `web/public/favicon.svg`
- Create: `web/src/main.tsx`
- Create: `web/src/App.tsx`
- Create: `web/src/routes.ts`
- Create: `web/src/ui/Frame.tsx`
- Create: `web/src/ui/parts.tsx`
- Create: `web/src/pages/About.tsx`
- Create: `web/src/pages/about.css`
- Create: `web/src/pages/Missing.tsx`
- Test: `web/src/App.test.tsx`

**Depends on:** Task 22, Task 29, Task 38
**Effort:** medium
**Provides:** `PageEntry { path: string; title: string; Page: () => ReactNode } and Frame({ pages, children }) from web/src/ui/Frame.tsx`, `HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx`, `CONTACT_RULE: string and NOT_AN_ANSWER: string from web/src/ui/parts.tsx`, `PAGES: readonly PageEntry[] from web/src/routes.ts`
**Requires:** `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `npm packages react-router 8.5.5, @fontsource-variable/newsreader 5.3.1 and @fontsource/courier-prime 5.3.1`, `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

The bar, the foot, the router, the parts that several pages share, and the first page. `web/src/routes.ts` is the one list of pages: each later page task adds its line there.

- The texts on the About page were checked against the spec. Do not reword them.
- When the address changes, the focus moves to the page and the browser title changes, so that a screen reader notices.

From earlier tasks, ready to use:

```text
web/src/ui/tokens.css and base.css: the tokens and the shared classes
npm packages react-router 8.5.5, @fontsource-variable/newsreader 5.3.1 and @fontsource/courier-prime 5.3.1
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
```

- [ ] **Step 1: Write the failing test**

Create `web/src/App.test.tsx`:

```tsx
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { readFileSync } from "node:fs";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";

beforeEach(() => vi.stubGlobal("scrollTo", vi.fn()));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const open = (path: string) => render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);

test("About credits every source with its licence and names no endorsement", () => {
  open("/about");
  expect(document.title).toBe("About · Sounds Like Home");
  const text = document.body.textContent ?? "";
  for (const words of ["© OpenStreetMap contributors", "ODbL", "CC BY 4.0", "GODL-India", "CC0", "Saroo Brierley", "have not endorsed it", "Child Welfare Committee", "outside AI model"]) {
    expect(text).toContain(words);
  }
});

test("an unknown address says so, and a link moves the focus to the new page", () => {
  open("/nowhere");
  expect(screen.getByRole("heading", { level: 1 }).textContent).toContain("no page at this address");
  fireEvent.click(screen.getByRole("link", { name: "About this project" }));
  expect(document.title).toBe("About · Sounds Like Home");
  expect(document.activeElement).toBe(screen.getByRole("main"));
});

test("the page file asks for nothing from another website", () => {
  expect(readFileSync("index.html", "utf-8")).not.toMatch(/https?:/);
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/App.test.tsx`
Expected: FAIL. The message contains `Cannot find module './App'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write the page file and its icon**

Create `web/index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="description" content="Turns the few things a lost person remembers into a ranked, explained shortlist of places in India to call." />
    <meta name="theme-color" content="#ffffff" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <title>Sounds Like Home</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

Create `web/public/favicon.svg`:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#ee0000"/><g fill="#fff"><circle cx="16" cy="7" r="2.6"/><circle cx="10.5" cy="12.5" r="2.6"/><circle cx="21.5" cy="12.5" r="2.6"/><circle cx="10.5" cy="19" r="2.6"/><circle cx="21.5" cy="19" r="2.6"/><circle cx="10.5" cy="25.5" r="2.6"/><circle cx="21.5" cy="25.5" r="2.6"/></g></svg>
```

- [ ] **Step 4: Write the frame and the shared parts**

Create `web/src/ui/Frame.tsx`:

```tsx
/** What surrounds every page: the bar, the page itself and the foot. */

import { useEffect, useRef, type ReactNode } from "react";
import { Link, NavLink, useLocation } from "react-router";

export interface PageEntry {
  path: string;
  title: string;
  Page: () => ReactNode;
}

export function Frame({ pages, children }: { pages: readonly PageEntry[]; children: ReactNode }) {
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  const shown = useRef(pathname);

  useEffect(() => {
    const title = pages.find((page) => page.path === pathname)?.title;
    document.title = title ? `${title} · Sounds Like Home` : "Sounds Like Home";
    if (shown.current === pathname) return; // the first page keeps the browser's own focus
    shown.current = pathname;
    window.scrollTo(0, 0);
    main.current?.focus({ preventScroll: true });
  }, [pages, pathname]);

  return (
    <>
      <a className="skip label" href="#main">Skip to the page</a>
      <header className="bar">
        <div className="bar-in">
          <Link className="label" to="/">Sounds Like Home</Link>
          <nav aria-label="Pages">
            {pages.map((page) => <NavLink className="label" key={page.path} to={page.path} end>{page.title}</NavLink>)}
          </nav>
        </div>
      </header>
      <main id="main" ref={main} tabIndex={-1}>{children}</main>
      <footer className="foot">
        <div className="label">
          <span>A shortlist, not an answer</span>
          <span><Link to="/about">Data from OpenStreetMap contributors and others</Link></span>
        </div>
      </footer>
    </>
  );
}
```

Create `web/src/ui/parts.tsx`:

```tsx
/** Small parts that several pages use. */

import type { ReactNode } from "react";
import type { Evidence } from "../data/types";

/** A house made of dots. */
export function HouseMark() {
  const dots = [[16, 5], [9.5, 11.5], [22.5, 11.5], [9.5, 19], [22.5, 19], [9.5, 26.5], [22.5, 26.5]];
  return (
    <svg className="mark" viewBox="0 0 32 32" aria-hidden="true">
      {dots.map(([x, y]) => <circle key={`${x} ${y}`} cx={x} cy={y} r="3" />)}
    </svg>
  );
}

/** A page part that opens with a hairline and a heading. */
export function Section({ title, id, children }: { title: string; id: string; children: ReactNode }) {
  return (
    <section className="section" aria-labelledby={id}>
      <h2 id={id}>{title}</h2>
      {children}
    </section>
  );
}

/** A typewriter label with something below it. */
export function Group({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="group">
      <h3 className="label">{label}</h3>
      {children}
    </div>
  );
}

export function Waiting({ children }: { children: ReactNode }) {
  return <p className="quiet" role="status">{children}</p>;
}

/** A failure in the server's own words, with a way to try again. */
export function Trouble({ message, retry }: { message: string; retry?: () => void }) {
  return (
    <div role="alert">
      <p className="problem">{message}</p>
      {retry && <button className="action" type="button" onClick={retry}>Try again</button>}
    </div>
  );
}

const SUPPORT: Record<Evidence["support"], string> = {
  for: "● For", weak: "◐ Weak", against: "○ Against", unknown: "– Unknown",
};

/** What each clue says about one place. */
export function EvidenceList({ evidence }: { evidence: Evidence[] }) {
  return (
    <ul className="evidence">
      {evidence.map((item) => (
        <li key={item.clue_id}>
          <span className="label">{SUPPORT[item.support]}</span>
          <span>{item.text}</span>
        </li>
      ))}
    </ul>
  );
}

export const CONTACT_RULE = "Whether to make contact is for the authorised caseworker and the Child Welfare Committee, "
  + "because some children ran from home.";
export const NOT_AN_ANSWER = "This is a shortlist, not an answer. A share is a part of the total weight, not the chance "
  + "that a place is right.";
```

- [ ] **Step 5: Write the About page and the page for unknown addresses**

Create `web/src/pages/About.tsx`:

```tsx
/** The About page: limits, safety rules, privacy and credits. Fixed text only. */

import { CONTACT_RULE, Group, HouseMark } from "../ui/parts";
import "./about.css";

const LIMITS = [
  "It searches India only, and only places that are in our data.",
  "It ranks places by how well they fit the clues. It cannot tell whether a clue is true.",
  "Many official villages have no exact position in our data. They are placed at the centre of their sub-district and marked.",
  "Train times come from a public timetable file. They are a guide and not a record of any one journey.",
  "The Hindi and Bengali example notes were written by an AI model and nobody has checked them.",
];

const RULES = [
  "No clue can remove a place. A wrong clue costs a place some weight and never all of it.",
  "It says nothing about nationality or citizenship. A spoken language is kept as a note and never scored.",
  "It does not ask for a name, a photo or a school.",
  "It stops at places to call. " + CONTACT_RULE,
  "It draws no borders. The dots are railway stations.",
];

const PRIVACY = [
  "If you press “Read the notes”, the notes go to an outside AI model run by Adaption. Please leave out people’s names.",
  "If you type clues by hand, nothing goes to an AI model.",
  "We do not store or log notes or clues. There are no accounts and no cookies, and nothing is saved in your browser.",
];

const DATA: { name: string; use: string; licence: string; url: string }[] = [
  { name: "© OpenStreetMap contributors", use: "Villages, towns and neighbourhoods", licence: "ODbL", url: "https://www.openstreetmap.org/copyright" },
  { name: "GeoNames", use: "Places, rivers, hills and other spellings", licence: "CC BY 4.0", url: "https://www.geonames.org/" },
  { name: "Local Government Directory", use: "Official villages", licence: "GODL-India", url: "https://lgdirectory.gov.in/" },
  { name: "DataMeet railways", use: "Stations and trains", licence: "CC0", url: "https://github.com/datameet/railways" },
];

const Rows = ({ rows }: { rows: string[] }) => <ul className="ruled">{rows.map((row) => <li key={row}>{row}</li>)}</ul>;

export function AboutPage() {
  return (
    <div className="page">
      <div className="intro">
        <HouseMark />
        <h1>Sounds Like Home turns the few things a lost person remembers into a ranked list of places in India to call, with the reasons for each.</h1>
      </div>
      <div className="section halves">
        <div className="plate about-plate"><HouseMark /></div>
        <div>
          <Group label="Who it is for">
            <p>A caseworker or anti-trafficking officer with a page of interview notes, looking for the next place to call.</p>
          </Group>
          <Group label="Safety rules"><Rows rows={RULES} /></Group>
          <Group label="Limits"><Rows rows={LIMITS} /></Group>
          <Group label="Privacy"><Rows rows={PRIVACY} /></Group>
          <Group label="Data">
            <ul className="ruled">
              {DATA.map((source) => (
                <li key={source.name}>
                  <span><a href={source.url} rel="noreferrer">{source.name}</a><br /><span className="quiet">{source.use}</span></span>
                  <span className="label quiet">{source.licence}</span>
                </li>
              ))}
            </ul>
          </Group>
          <Group label="Saroo Brierley">
            <p>The Story page follows the true story that Saroo Brierley tells in his book A Long Way Home. He and his publishers have no connection with this project and have not endorsed it.</p>
          </Group>
        </div>
      </div>
    </div>
  );
}
```

Create `web/src/pages/about.css`:

```css
.about-plate { position: sticky; top: calc(var(--bar) + 20px); display: grid; place-content: center; aspect-ratio: 1; background: var(--blue); }
.about-plate .mark { width: 220px; height: 220px; }
@media (max-width: 1000px) {
  .about-plate { position: relative; top: 0; aspect-ratio: 3 / 2; }
  .about-plate .mark { width: 120px; height: 120px; }
}
```

Create `web/src/pages/Missing.tsx`:

```tsx
/** Shown for an address that has no page. */

import { Link } from "react-router";

export function MissingPage() {
  return (
    <div className="page">
      <div className="intro">
        <h1>There is no page at this address.</h1>
        <p className="actions"><Link className="action" to="/about">About this project</Link></p>
      </div>
    </div>
  );
}
```

- [ ] **Step 6: Write the list of pages, the app and its start**

Create `web/src/routes.ts`:

```ts
/** Every page, in the order of the bar. The router and the bar both use this list. */

import { AboutPage } from "./pages/About";
import type { PageEntry } from "./ui/Frame";

export const PAGES: readonly PageEntry[] = [
  { path: "/about", title: "About", Page: AboutPage },
];
```

Create `web/src/App.tsx`:

```tsx
/** Shows the page that belongs to the address. */

import { Route, Routes } from "react-router";
import { PAGES } from "./routes";
import { MissingPage } from "./pages/Missing";
import { Frame } from "./ui/Frame";

export function App() {
  return (
    <Frame pages={PAGES}>
      <Routes>
        {PAGES.map(({ path, Page }) => <Route key={path} path={path} element={<Page />} />)}
        <Route path="*" element={<MissingPage />} />
      </Routes>
    </Frame>
  );
}
```

Create `web/src/main.tsx`:

```tsx
import "@fontsource-variable/newsreader/opsz.css";
import "@fontsource/courier-prime/400.css";
import "./ui/tokens.css";
import "./ui/base.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router";
import { App } from "./App";

const root = document.getElementById("root");
if (!root) throw new Error("index.html has no root element");
createRoot(root).render(<StrictMode><BrowserRouter><App /></BrowserRouter></StrictMode>);
```

- [ ] **Step 7: Check that the pages build**

Run: `npm --prefix web run build`
Expected: `web/dist/index.html` is written. Git ignores this folder.

- [ ] **Step 8: The gate**

Run: `npm --prefix web test -- src/App.test.tsx`
Expected: PASS

- [ ] **Step 9: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): page frame, router and the About page`

### Task 40: The field of station dots

**Files:**
- Create: `web/src/ui/dots.ts`
- Create: `web/src/ui/DotField.tsx`
- Create: `web/src/ui/dots.css`
- Test: `web/src/ui/dots.test.ts`
- Test: `web/src/ui/DotField.test.tsx`

**Depends on:** Task 22, Task 29, Task 38, Task 39
**Effort:** high
**Provides:** `Pin { key: string; lat: number; lon: number; text: string; kind: "ring" | "number"; side?: "left" | "right" } from web/src/ui/DotField.tsx`, `DotField({ stations, weights?, pins?, label, children? }) from web/src/ui/DotField.tsx`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`, `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

The red plate with one white dot for each station. A dot gets bigger and brighter with its share of the weight. `dots.ts` holds the sums and is tested on its own; `DotField.tsx` only draws.

- **A dot may fade but may never disappear** (safety rule 1). A test guards this.
- No map tiles, coastlines or borders (safety rule 5).
- The tests print `Not implemented: HTMLCanvasElement's getContext()`. That is only a notice: the test browser cannot draw.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
web/src/ui/tokens.css and base.css: the tokens and the shared classes
HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx
```

- [ ] **Step 1: Write the failing tests**

Create `web/src/ui/dots.test.ts`:

```ts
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
```

Create `web/src/ui/DotField.test.tsx`:

```tsx
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { STATIONS } from "../data/testing";
import { DotField } from "./DotField";
import { EvidenceList, Trouble } from "./parts";

afterEach(cleanup);

test("the picture has a text for screen readers, and pins are named", () => {
  render(<DotField stations={STATIONS} label="3 stations as dots." pins={[{ key: "a", lat: 25, lon: 81, text: "Birpat", kind: "ring" }]} />);
  expect(screen.getByRole("img", { name: "3 stations as dots." })).toBeTruthy();
  expect(screen.getByText("Birpat")).toBeTruthy();
});

test("the plate is there before the stations are", () => {
  render(<DotField stations={null} label="Loading"><p>Note</p></DotField>);
  expect(screen.getByText("Note")).toBeTruthy();
});

test("evidence says in words whether a clue speaks for or against a place", () => {
  render(<EvidenceList evidence={[
    { clue_id: "a", support: "for", fit: 1, text: "One." }, { clue_id: "b", support: "against", fit: 0, text: "Two." },
    { clue_id: "c", support: "weak", fit: 0.4, text: "Three." }, { clue_id: "d", support: "unknown", fit: 0.1, text: "Four." }]} />);
  expect(screen.getAllByRole("listitem").map((item) => item.textContent)).toEqual(["● ForOne.", "○ AgainstTwo.", "◐ WeakThree.", "– UnknownFour."]);
});

test("a problem is announced", () => {
  render(<Trouble message="Not available." />);
  expect(screen.getByRole("alert").textContent).toBe("Not available.");
});
```

- [ ] **Step 2: Run them to see them fail**

Run: `npm --prefix web test -- src/ui/dots.test.ts src/ui/DotField.test.tsx`
Expected: FAIL. The message contains `Cannot find module './dots'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/ui/dots.ts`**

Create `web/src/ui/dots.ts`:

```ts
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
```

- [ ] **Step 4: Write `web/src/ui/DotField.tsx` and its styles**

Create `web/src/ui/DotField.tsx`:

```tsx
/** All railway stations as dots on a red plate. The dots draw the country by themselves: no map, no borders. */

import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import type { Stations } from "../data/types";
import { type Box, fitTo, looksOf } from "./dots";
import "./dots.css";

export interface Pin {
  key: string;
  lat: number;
  lon: number;
  text: string;
  /** "ring" circles a dot and names it. "number" is a small numbered disc. */
  kind: "ring" | "number";
  /** Which side the name goes on, when there is room. */
  side?: "left" | "right";
}

const FADE_MS = 700;
const stillness = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;

export function DotField({ stations, weights, pins = [], label, children }: {
  stations: Stations | null;
  weights?: number[] | undefined;
  pins?: Pin[];
  /** What a screen reader says in place of the picture. */
  label: string;
  children?: ReactNode;
}) {
  const field = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const drawn = useRef<ReturnType<typeof looksOf> | null>(null);
  const [box, setBox] = useState<Box>({ width: 840, height: 840 });

  useEffect(() => {
    const element = field.current;
    if (!element || typeof ResizeObserver === "undefined") return;
    const watcher = new ResizeObserver(() => {
      if (element.clientWidth > 0) setBox({ width: element.clientWidth, height: element.clientHeight });
    });
    watcher.observe(element);
    return () => watcher.disconnect();
  }, []);

  const fit = useMemo(() => (stations ? fitTo(stations, box) : null), [stations, box]);
  const target = useMemo(() => (stations ? looksOf(stations.names.length, weights) : null), [stations, weights]);

  useEffect(() => {
    const pen = canvas.current?.getContext?.("2d");
    if (!canvas.current || !pen || !stations || !fit || !target) return;
    const sharp = window.devicePixelRatio || 1;
    canvas.current.width = Math.round(box.width * sharp);
    canvas.current.height = Math.round(box.height * sharp);
    const unit = Math.min(box.width, box.height) / 1000;
    const points = stations.lat.map((lat, index) => fit(lat, stations.lon[index] ?? 0));
    const order = points.map((_, index) => index).sort((a, b) => (target.radius[a] ?? 0) - (target.radius[b] ?? 0));
    const from = drawn.current ?? { radius: target.radius, alpha: new Float32Array(points.length) };
    const blend = (a = 0, b = 0, part = 1) => a + (b - a) * part;

    const draw = (part: number) => {
      const now = { radius: new Float32Array(points.length), alpha: new Float32Array(points.length) };
      pen.setTransform(sharp, 0, 0, sharp, 0, 0);
      pen.clearRect(0, 0, box.width, box.height);
      pen.fillStyle = "#ffffff";
      for (const index of order) {
        const [x, y] = points[index] ?? [0, 0];
        const radius = blend(from.radius[index], target.radius[index], part);
        const alpha = blend(from.alpha[index], target.alpha[index], part);
        now.radius[index] = radius;
        now.alpha[index] = alpha;
        pen.globalAlpha = alpha;
        pen.beginPath();
        pen.arc(x, y, Math.max(0.6, radius * unit), 0, 2 * Math.PI);
        pen.fill();
      }
      drawn.current = now;
    };

    if (stillness()) return draw(1);
    let frame = 0;
    const start = performance.now();
    const step = (time: number) => {
      const part = Math.min(1, Math.max(0, time - start) / FADE_MS);
      draw(1 - (1 - part) ** 3);
      if (part < 1) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    return () => cancelAnimationFrame(frame);
  }, [stations, fit, target, box]);

  return (
    <div className="plate dots">
      <div className="field" ref={field}>
        <canvas ref={canvas} role="img" aria-label={label} />
        {fit && pins.map((pin) => {
          const [x, y] = fit(pin.lat, pin.lon);
          const wanted = pin.side ?? "right";
          const side = x > box.width * 0.72 ? "left" : x < box.width * 0.28 ? "right" : wanted;
          return (
            <span className={`pin pin-${pin.kind} pin-${side}`} key={pin.key} style={{ left: x, top: y }} aria-hidden="true">
              <span className="label">{pin.text}</span>
            </span>
          );
        })}
      </div>
      {children}
    </div>
  );
}
```

Create `web/src/ui/dots.css`:

```css
/* The red plate with one white dot for each station. */
.dots { background: var(--red); color: var(--paper); }
.dots .field { position: absolute; inset: 0 0 36px; }
.dots canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
.dots .note { position: absolute; left: 24px; right: 24px; bottom: 20px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 24px; }
.dots .empty { position: absolute; inset: 0; display: grid; place-content: center; padding: 24px; text-align: center; }
.dots .problem { color: inherit; }

.pin { position: absolute; width: 0; height: 0; transition: left 0.3s ease-out, top 0.3s ease-out; }
.pin .label { position: absolute; white-space: nowrap; }
.pin-ring::before { content: ""; position: absolute; left: -13px; top: -13px; width: 26px; height: 26px; border: 2px solid var(--ink); border-radius: 50%; }
.pin-ring .label { top: -13px; padding: 5px 8px 3px; border-radius: 4px; background: var(--ink); color: var(--paper); }
.pin-ring.pin-right .label { left: 20px; }
.pin-ring.pin-left .label { right: 20px; }
.pin-number .label { left: -12px; top: -12px; width: 24px; height: 24px; padding-top: 4px; border-radius: 50%; background: var(--paper); color: var(--ink); box-shadow: 0 0 0 1.5px var(--ink); font-size: 13px; letter-spacing: 0; text-align: center; }

@media (max-width: 700px) {
  .dots .field { bottom: 76px; }
  .dots .note { left: 16px; right: 16px; bottom: 14px; }
}
```

- [ ] **Step 5: The gate**

Run: `npm --prefix web test -- src/ui/dots.test.ts src/ui/DotField.test.tsx`
Expected: PASS

- [ ] **Step 6: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): field of station dots`

### Task 41: The Story page

**Files:**
- Create: `web/src/pages/Story.tsx`
- Create: `web/src/pages/story.css`
- Modify: `web/src/routes.ts`
- Test: `web/src/pages/Story.test.tsx`

**Depends on:** Task 22, Task 24, Task 29, Task 30, Task 32, Task 38, Task 39, Task 40
**Effort:** high
**Provides:** `StoryPage() from web/src/pages/Story.tsx, in PAGES at /story`
**Requires:** `eval/results/lion.json, committed`, `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`, `shareText(share: number): string from web/src/data/words.ts`, `placeText(place: Place): string from web/src/data/words.ts`, `types from web/src/data/useStory.ts: StoryState`, `useStory(): StoryState from web/src/data/useStory.ts`, `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx`, `CONTACT_RULE: string and NOT_AN_ANSWER: string from web/src/ui/parts.tsx`, `PAGES: readonly PageEntry[] from web/src/routes.ts`, `Pin { key: string; lat: number; lon: number; text: string; kind: "ring" | "number"; side?: "left" | "right" } from web/src/ui/DotField.tsx`, `DotField({ stations, weights?, pins?, label, children? }) from web/src/ui/DotField.tsx`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

The money shot. The red plate and its caption fill one screen of 1920 × 1080. "Next" or the right arrow key adds a clue, waits for the live ranking, and later tells the answer and the closing lines.

- **Every sentence about the ranking is made from the answer that came back.** Never write that Burhanpur wins, and never add a prepared rank.
- The tests use the invented story only. Do not add a test that says where the real station ranks.
- While a ranking is on its way, "Next" does nothing, so that no result is skipped in the recording.
- The tests print `Not implemented: HTMLCanvasElement's getContext()`. That is only a notice: the test browser cannot draw.

From earlier tasks, ready to use:

```text
eval/results/lion.json, committed
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
shareText(share: number): string from web/src/data/words.ts
placeText(place: Place): string from web/src/data/words.ts
types from web/src/data/useStory.ts: StoryState
useStory(): StoryState from web/src/data/useStory.ts
web/src/ui/tokens.css and base.css: the tokens and the shared classes
HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx
CONTACT_RULE: string and NOT_AN_ANSWER: string from web/src/ui/parts.tsx
PAGES: readonly PageEntry[] from web/src/routes.ts
Pin { key: string; lat: number; lon: number; text: string; kind: "ring" | "number"; side?: "left" | "right" } from web/src/ui/DotField.tsx
DotField({ stations, weights?, pins?, label, children? }) from web/src/ui/DotField.tsx
```

- [ ] **Step 1: Write the failing test**

Create `web/src/pages/Story.test.tsx`:

```tsx
import { act, cleanup, configure, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { PLACE, SHORTLIST, STATIONS, STORY, fakeServer } from "../data/testing";
import { StoryPage, describeResult } from "./Story";

configure({ asyncUtilTimeout: 4000 }); // slow computers
const WEIGHTS = [[0.6, 0.3, 0.1], [0.7, 0.2, 0.1]];
const leader = { ...PLACE, name: "Tamsol Jn", station_code: "TML" };
const ranked = (body: unknown) => ({
  ...SHORTLIST, scope: "stations", lines: [{ ...SHORTLIST.lines[0], place: leader }],
  weights: WEIGHTS[(body as { clues: unknown[] }).clues.length - 1],
});
const press = (key: string) => fireEvent.keyDown(window, { key });
const text = () => document.body.textContent ?? "";

beforeEach(() => vi.stubGlobal("matchMedia", () => ({ matches: true })));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("the sentence describes the live result, whoever leads", () => {
  expect(describeResult("Birpat", 1, leader, 8697)).toBe("Birpat leads all 8,697 stations.");
  expect(describeResult("Birpat", 1200, leader, 8697)).toBe("Tamsol Jn leads. Birpat is number 1,200 of 8,697.");
  expect(describeResult("Birpat", null, leader, 8697)).toBe("");
});

test("the whole story runs from the keyboard, and a second place is told as a second place", async () => {
  fakeServer({ story: STORY, stations: STATIONS, rank: ranked });
  render(<StoryPage />);
  await screen.findByText("Once");
  await waitFor(() => expect(screen.getByRole("button", { name: "Next" }).getAttribute("aria-disabled")).toBe("false"));
  expect(text()).toContain("Searching");
  expect(screen.getByRole("button", { name: "Back" }).getAttribute("aria-disabled")).toBe("true");

  press("ArrowRight");
  expect(text()).toContain("Clue 1 of 2");
  press("ArrowRight"); // still ranking, so nothing is skipped
  expect(text()).toContain("Clue 1 of 2");
  await screen.findByText("Tamsol Jn leads. Birpat is number 2 of 3.");
  press("ArrowRight");
  await waitFor(() => expect(screen.getAllByText(/^After clue/)).toHaveLength(2));
  expect(text()).not.toContain("It was Birpat.");

  press("ArrowRight");
  expect(text()).toContain("It was Birpat.");
  press("ArrowRight");
  expect(text()).toContain("The end");
  expect(screen.getByRole("button", { name: "Next" }).getAttribute("aria-disabled")).toBe("true");
  press("ArrowLeft");
  expect(text()).toContain("It was Birpat.");

  fireEvent.click(screen.getByRole("button", { name: "Restart" }));
  expect(text()).toContain("Once");
  expect(screen.queryAllByText(/^After clue/)).toHaveLength(0);
  expect(text()).toContain("Not endorsed.");
});

test("a server that is down gives a message and a retry", async () => {
  let down = true;
  fakeServer({ story: STORY, rank: ranked, stations: () => (down ? [503, { error: { code: "loading", message: "Still loading." } }] : STATIONS) });
  render(<StoryPage />);
  expect((await screen.findByRole("alert")).textContent).toContain("Still loading.");
  down = false;
  await act(async () => fireEvent.click(screen.getByRole("button", { name: "Try again" })));
  await screen.findByText("Once");
  await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/pages/Story.test.tsx`
Expected: FAIL. The message contains `Cannot find module './Story'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/pages/Story.tsx`**

Create `web/src/pages/Story.tsx`:

```tsx
/** The Story page: one lost child's three clues, added one at a time, each ranked live by the server. */

import { useCallback, useEffect, useMemo, useState } from "react";
import type { Place, Shortlist } from "../data/types";
import { useStory } from "../data/useStory";
import { placeText, shareText } from "../data/words";
import { DotField, type Pin } from "../ui/DotField";
import { Group, NOT_AN_ANSWER, Trouble, Waiting } from "../ui/parts";
import "./story.css";

const number = (value: number) => value.toLocaleString("en-GB");

/** One sentence about the result that came back, whatever it is. */
export function describeResult(home: string, homeRank: number | null, leader: Place | null, count: number): string {
  if (homeRank === null || leader === null) return "";
  if (homeRank === 1) return `${home} leads all ${number(count)} stations.`;
  return `${leader.name} leads. ${home} is number ${number(homeRank)} of ${number(count)}.`;
}

function TopTen({ result }: { result: Shortlist }) {
  return (
    <details className="top-ten">
      <summary className="action">The leading stations as text</summary>
      <p className="small quiet">{NOT_AN_ANSWER}</p>
      <ol className="ruled">
        {result.lines.map((line) => (
          <li key={line.place.id}>
            <span>{placeText(line.place)}</span>
            <span className="label quiet">{shareText(line.share)}</span>
          </li>
        ))}
      </ol>
    </details>
  );
}

export function StoryPage() {
  const { story, stations, step, total, result, rankedStep, home, homeRank, ranking, finished, ...page } = useStory();
  const [beat, setBeat] = useState(0); // what is told after the last clue: the answer, then the closing lines
  const [ranks, setRanks] = useState<Record<number, number>>({});
  const beats = 1 + (story?.closing.length ?? 0);
  const ended = finished && beat === beats;
  const waiting = page.state !== "ready" || ranking;

  useEffect(() => {
    if (homeRank !== null && rankedStep > 0) setRanks((old) => ({ ...old, [rankedStep]: homeRank }));
  }, [homeRank, rankedStep]);

  const { next: nextClue, back: lastClue, restart: firstClue } = page;
  const next = useCallback(() => {
    if (waiting) return;
    if (step < total) nextClue();
    else setBeat((now) => Math.min(now + 1, beats));
  }, [waiting, step, total, nextClue, beats]);
  const back = useCallback(() => {
    if (beat > 0) setBeat(beat - 1);
    else lastClue();
  }, [beat, lastClue]);
  const restart = () => {
    setBeat(0);
    setRanks({});
    firstClue();
  };

  useEffect(() => {
    const press = (event: KeyboardEvent) => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      if (event.key === "ArrowRight") next();
      else if (event.key === "ArrowLeft") back();
    };
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  }, [next, back]);

  const leader = result?.lines[0]?.place ?? null;
  const homeName = story?.answer.station ?? "";
  const count = stations?.names.length ?? 0;
  const pins = useMemo(() => {
    const found: Pin[] = [];
    if (!stations || home === null || !result) return found;
    const [lat, lon] = [stations.lat[home], stations.lon[home]];
    if (lat !== undefined && lon !== undefined) {
      found.push({ key: "home", lat, lon, text: homeName, kind: "ring", side: "left" });
    }
    if (leader && leader.lat !== null && leader.lon !== null && leader.station_code !== story?.station_code) {
      found.push({ key: "leader", lat: leader.lat, lon: leader.lon, text: `Leading: ${leader.name}`, kind: "ring" });
    }
    return found;
  }, [stations, home, homeName, result, leader, story]);

  const sentence = describeResult(homeName, homeRank, leader, count);
  const told = finished && beat > 0;
  const over = step === 0 ? "The story" : told ? "What happened" : `Clue ${step} of ${total}`;
  const line = step === 0 ? story?.opening.join(" ")
    : told ? (beat === 1 ? story?.answer.text : story?.closing[beat - 2])
      : story?.steps[step - 1]?.remembered;

  return (
    <div className="story">
      <h1 className="hidden">Story</h1>
      <div className="story-stage">
        <DotField stations={stations} weights={result?.weights} pins={pins}
          label={`${number(count)} railway stations as dots. ${sentence}`}>
          <p className="note label">
            <span>{story?.searching}</span>
            <span>{result ? "Bigger and brighter: more weight" : "Each dot is a station"}</span>
          </p>
        </DotField>
        <div className="caption story-caption">
          {page.state === "failed" && <Trouble message={page.error ?? ""} retry={page.retry} />}
          {page.state === "loading" && <Waiting>Loading the stations.</Waiting>}
          {story && (
            <>
              <div className="story-line" key={`${step} ${beat}`} aria-live="polite">
                <p className="over">{over}</p>
                <p className="told">{line}</p>
              </div>
              <div className="story-result" aria-live="polite" aria-busy={ranking}>
                {ranking && <p className="quiet">Ranking {number(count)} stations.</p>}
                {!ranking && page.state === "ready" && step > 0 && <p>{sentence}</p>}
              </div>
              <div className="story-ranks">
                {step > 0 && <h2 className="label quiet" id="ranks">Rank of {homeName} among {number(count)}</h2>}
                <ol className="ruled" aria-labelledby={step > 0 ? "ranks" : undefined}>
                  {story.steps.map((_, index) => {
                    const rank = index < step ? ranks[index + 1] : undefined;
                    return rank === undefined ? null : (
                      <li key={index} aria-current={index + 1 === rankedStep ? "step" : undefined}>
                        <span>After clue {index + 1}</span>
                        <span className="rank">{number(rank)}</span>
                      </li>
                    );
                  })}
                </ol>
              </div>
              <div className="actions">
                <button className="action action-main" type="button" onClick={next} aria-disabled={waiting || ended}>Next</button>
                <button className="action" type="button" onClick={back} aria-disabled={step === 0}>Back</button>
                <button className="action" type="button" onClick={restart} aria-disabled={step === 0}>Restart</button>
              </div>
            </>
          )}
        </div>
      </div>
      {story && (
        <div className="page">
          {result && <TopTen result={result} />}
          <div className="section halves">
            <Group label="Credit"><p>{story.credit.text}</p></Group>
            <Group label="Sources">
              <ul className="ruled">
                {story.credit.sources.map((source) => (
                  <li key={source.url}><a href={source.url} rel="noreferrer">{source.publisher}</a></li>
                ))}
              </ul>
            </Group>
          </div>
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 4: Write `web/src/pages/story.css`**

Create `web/src/pages/story.css`:

```css
/* The stage fills one screen, so that the whole story can be recorded in one take. */
.story-stage { display: grid; grid-template-columns: 2fr 1fr; gap: clamp(28px, 3vw, 64px); align-items: center; min-height: calc(100svh - var(--bar)); padding: 0 var(--edge) 32px; }
.story-stage .dots { height: calc(100svh - var(--bar) - 32px); min-height: 480px; }
.story-line { min-height: calc(5 * 1.2 * clamp(24px, 2.1vw, 40px)); animation: told 0.6s ease-out both; }
.story-line .told { font-size: clamp(24px, 2.1vw, 40px); line-height: 1.2; }
.story-caption .over { font-size: clamp(20px, 1.4vw, 26px); }
.story-result { min-height: 3em; }
.story-ranks { min-height: 196px; }
.story-ranks h2 { margin-bottom: 12px; font-size: var(--label); }
.story-ranks li { color: var(--quiet); }
.story-ranks li[aria-current] { color: var(--ink); }
.story-ranks .rank { font-size: var(--head); line-height: 1.1; font-variant-numeric: lining-nums tabular-nums; }
.top-ten { padding: 28px 0 56px; }
.top-ten summary { display: inline-block; list-style: none; }
.top-ten summary::-webkit-details-marker { display: none; }
.top-ten p { margin: 20px 0 14px; }

@keyframes told { from { opacity: 0; transform: translateY(8px); } }

@media (max-width: 1000px) {
  .story-stage { grid-template-columns: minmax(0, 1fr); min-height: 0; align-items: start; }
  .story-stage .dots { height: min(56svh, 100vw); min-height: 320px; }
  .story-line, .story-ranks { min-height: 0; }
}
```

- [ ] **Step 5: Add the page to the list**

Replace all of `web/src/routes.ts` with:

```ts
/** Every page, in the order of the bar. The router and the bar both use this list. */

import { AboutPage } from "./pages/About";
import { StoryPage } from "./pages/Story";
import type { PageEntry } from "./ui/Frame";

export const PAGES: readonly PageEntry[] = [
  { path: "/story", title: "Story", Page: StoryPage },
  { path: "/about", title: "About", Page: AboutPage },
];
```

- [ ] **Step 6: The gate**

Run: `npm --prefix web test -- src/pages/Story.test.tsx`
Expected: PASS

- [ ] **Step 7: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): Story page`

### Task 42: The Results page

**Files:**
- Create: `web/src/pages/Results.tsx`
- Create: `web/src/pages/results.css`
- Modify: `web/src/routes.ts`
- Test: `web/src/pages/Results.test.tsx`

**Depends on:** Task 22, Task 25, Task 29, Task 30, Task 31, Task 38, Task 39, Task 41
**Effort:** high
**Provides:** `ResultsPage() from web/src/pages/Results.tsx, in PAGES at /results`
**Requires:** `eval/results/results.json`, `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`, `shareText(share: number): string from web/src/data/words.ts`, `useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts`, `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx`, `PAGES: readonly PageEntry[] from web/src/routes.ts`, `StoryPage() from web/src/pages/Story.tsx, in PAGES at /story`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

Shows the claim sentence, the three first-ten counts, every case of every group with its rank for each method, the spelling tests, the lock and the admissions.

- **Misses are written as large as hits.** No case may be hidden, folded away or sorted by result.
- The claim, the hit rule and the admissions are shown word for word as the server sends them.
- Links show the publisher and the date, never the address, because an address can hold a person's name (safety rule 3).

From earlier tasks, ready to use:

```text
eval/results/results.json
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
getResults(signal?: AbortSignal): Promise<Results> from web/src/data/api.ts
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
shareText(share: number): string from web/src/data/words.ts
useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts
web/src/ui/tokens.css and base.css: the tokens and the shared classes
HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx
PAGES: readonly PageEntry[] from web/src/routes.ts
StoryPage() from web/src/pages/Story.tsx, in PAGES at /story
```

- [ ] **Step 1: Write the failing test**

Create `web/src/pages/Results.test.tsx`:

```tsx
import { cleanup, configure, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { fakeServer } from "../data/testing";
import type { CaseGroup, CaseResult, Results } from "../data/types";
import { ResultsPage, guessShown, rankShown } from "./Results";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

configure({ asyncUtilTimeout: 4000 }); // slow computers
const CASE: CaseResult = {
  id: "new-01", title: "An invented case", note: "",
  clues: [{ kind: "travel", names: ["Kolvihar"], hours: 9, text: null }, { kind: "other", names: [], hours: null, text: "speaks Uplandic" }],
  home: { name: "Tamsol", sub_district: null, district: "Eastdist", state: "Upland", position: "exact" },
  sources: [{ publisher: "The Paper", date: "2020-01-02", url: "https://example.org/some-persons-name" }],
  ranks: {
    ranking: { folded: 4, unfolded: 9, first: null }, fuzzy: { folded: null, unfolded: 40000, first: null },
    ai: { rank: null, guesses: 10, problem: null },
  },
};
const group = (id: CaseGroup["id"], title: string, item: CaseResult): CaseGroup => ({
  id, title, counted: id === "new", cases: [item],
  totals: [{ method: "ranking", title: "Our ranking", view: "folded", top1: 0, top10: 1, top50: 1 },
    { method: "ai", title: "The AI model on its own", view: "guesses", top1: 0, top10: 0, top50: null }],
});
const RESULTS: Results = {
  made_at: "2026-12-25T09:00:00+00:00", lock: { commit: "abcdef0123456789", time: "2026-12-24T16:20:00+01:00" },
  changes_after_lock: [{ date: "2026-12-25", text: "A bug was fixed." }],
  claim: { outcome: "level", text: "About the same.", ranking: 1, ai: 0, cases: 1 },
  hit_rule: "Within 30 km.", ai_model: "big", searched: { stations: 3, places: 14 },
  groups: [group("new", "New cases", CASE), group("tuning", "Tuning cases", CASE),
    group("lion", "One known case", { ...CASE, ranks: { ...CASE.ranks, ai: null } })],
  lion_stations: { rank: 2, share: 0.1, first: "Birpat", rank_after_each_clue: [3, null, 2] },
  spelling_tests: [{ id: "spellings", title: "Held-out spellings", note: "A note.", count: 10,
    methods: [{ method: "sound", title: "Our sound-alike model", top1: 5, top10: 8, top50: 9 }] }],
  admissions: ["Case numbers are small."],
};

test("ranks and misses are written out", () => {
  expect(rankShown({ folded: 10, unfolded: 1234, first: null })).toEqual({ main: "10", more: "1,234 without folding", hit: true });
  expect(rankShown({ folded: null, unfolded: 40000, first: null })).toEqual({ main: "Past 2,000", more: "40,000 without folding", hit: false });
  expect(guessShown({ rank: null, guesses: 10, problem: null })).toMatchObject({ main: "Missed", hit: false });
  expect(guessShown({ rank: null, guesses: 0, problem: "timeout" })).toMatchObject({ main: "No answer", more: "timeout" });
  expect(guessShown(null).main).toBe("Not asked");
});

test("the page shows the claim, every group, the lock, the changes and the admissions", async () => {
  fakeServer({ results: RESULTS });
  render(<ResultsPage />);
  await screen.findByRole("heading", { level: 1, name: "About the same." });
  expect(screen.getAllByText("An invented case")).toHaveLength(3);
  const text = document.body.textContent ?? "";
  for (const words of ["Within 30 km.", "24 December 2026, 15:20 UTC", "abcdef0123", "A bug was fixed.", "Case numbers are small.",
    "By train to “Kolvihar”, about 9 hours", "speaks Uplandic (not used)", "Missed", "Past 2,000", "Not asked", "Held-out spellings", "50%"]) {
    expect(text).toContain(words);
  }
});

test("a link never shows its address, because that can hold a person's name", async () => {
  fakeServer({ results: RESULTS });
  render(<ResultsPage />);
  const links = await screen.findAllByRole("link", { name: "The Paper, 2 January 2020" });
  expect(links).toHaveLength(3);
  expect(document.body.textContent).not.toContain("some-persons-name");
});

test("the counts at the top are the ones that the claim is about", async () => {
  fakeServer({ results: RESULTS });
  render(<ResultsPage />);
  const section = await screen.findByRole("region", { name: "New cases" });
  expect(within(section).getAllByText("In the first ten, of 1 new cases")).toHaveLength(2);
});

test("missing results are said to be missing", async () => {
  fakeServer({ results: [404, { error: { code: "no_results", message: "The results have not been produced yet." } }] });
  render(<ResultsPage />);
  expect((await screen.findByRole("alert")).textContent).toContain("have not been produced yet");
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/pages/Results.test.tsx`
Expected: FAIL. The message contains `Cannot find module './Results'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/pages/Results.tsx`**

Create `web/src/pages/Results.tsx`:

```tsx
/** The Results page: what we may claim, every case with its rank, and everything we must admit. */

import type { ReactNode } from "react";
import { getResults } from "../data/api";
import type { CaseGroup, CaseResult, GroupTotal, MethodRanks, Results, SpellingTest } from "../data/types";
import { useResource } from "../data/useResource";
import { shareText } from "../data/words";
import { Group, HouseMark, Section, Trouble, Waiting } from "../ui/parts";
import "./results.css";

const number = (value: number) => value.toLocaleString("en-GB");
const day = (text: string) => new Date(text).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
const moment = (text: string) => `${day(text)}, ${new Date(text).toISOString().slice(11, 16)} UTC`;

const VIEWS: Record<GroupTotal["view"], string> = {
  folded: "neighbours folded", unfolded: "without folding", guesses: "ten guesses",
};

type Shown = { main: string; more: string; hit: boolean };

/** How the rank from a search is written. A miss is written out as clearly as a hit. */
export function rankShown({ folded, unfolded }: MethodRanks): Shown {
  const plain = unfolded === null ? "not found without folding" : `${number(unfolded)} without folding`;
  if (folded === null) return { main: "Past 2,000", more: plain, hit: false };
  return { main: number(folded), more: plain, hit: folded <= 10 };
}

export function guessShown(ai: CaseResult["ranks"]["ai"]): Shown {
  if (ai === null) return { main: "Not asked", more: "this case never goes to an AI model", hit: false };
  if (ai.problem !== null) return { main: "No answer", more: ai.problem, hit: false };
  if (ai.rank === null) return { main: "Missed", more: `not in ${ai.guesses} guesses`, hit: false };
  return { main: number(ai.rank), more: `of ${ai.guesses} guesses`, hit: ai.rank <= 10 };
}

function clueShown({ kind, names, hours, text }: CaseResult["clues"][number]): string {
  const said = names.map((name) => `“${name}”`).join(" or ");
  const time = hours === null ? "" : `, about ${hours} hours`;
  switch (kind) {
    case "name": return `Called ${said}`;
    case "near": return `Near ${said}${time}`;
    case "travel": return `By train to ${said}${time}`;
    case "region": return `In ${said}`;
    case "guess": return `AI guess: ${said}`;
    case "other": return `${text ?? names.join(", ")} (not used)`;
  }
}

function Rank({ method, shown }: { method: string; shown: Shown }) {
  return (
    <li className={shown.hit ? "hit" : "miss"}>
      <span>{method}<br /><span className="small quiet">{shown.more}</span></span>
      <span className="rank">{shown.main}</span>
    </li>
  );
}

function Case({ item }: { item: CaseResult }) {
  const { home, ranks } = item;
  return (
    <li className="case">
      <div>
        <h3>{item.title}</h3>
        <p className="quiet">{[home.name, home.sub_district, home.district, home.state].filter(Boolean).join(", ")}</p>
        {home.position !== "exact" && <p className="small quiet">Position used: {home.position}</p>}
        {item.note && <p className="small quiet">{item.note}</p>}
        <p className="actions">
          {item.sources.map((source) => (
            <a className="action" key={source.url} href={source.url} rel="noreferrer">
              {source.publisher}{source.date && `, ${day(source.date)}`}
            </a>
          ))}
        </p>
      </div>
      <ul className="case-clues">
        {item.clues.map((clue, index) => <li key={index}>{clueShown(clue)}</li>)}
      </ul>
      <ul className="ruled">
        <Rank method="Our ranking" shown={rankShown(ranks.ranking)} />
        <Rank method="Ordinary fuzzy search" shown={rankShown(ranks.fuzzy)} />
        <Rank method="The AI model on its own" shown={guessShown(ranks.ai)} />
      </ul>
    </li>
  );
}

function Table({ caption, head, rows }: { caption: string; head: string[]; rows: { key: string; name: ReactNode; cells: string[] }[] }) {
  return (
    <div className="table" tabIndex={0} role="region" aria-label={caption}>
      <table>
        <caption className="hidden">{caption}</caption>
        <thead><tr>{head.map((text) => <th className="label" scope="col" key={text}>{text}</th>)}</tr></thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key}>
              <th scope="row">{row.name}</th>
              {row.cells.map((cell, index) => <td key={index}>{cell}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Totals({ group }: { group: CaseGroup }) {
  const shown = (value: number | null) => (value === null ? "Only ten" : String(value));
  return (
    <Table caption={`${group.title}: how often the right area came first, in the first ten and in the first fifty`}
      head={[`Of ${group.cases.length} case${group.cases.length === 1 ? "" : "s"}`, "First", "First ten", "First fifty"]}
      rows={group.totals.map((total) => ({
        key: `${total.method} ${total.view}`,
        name: <>{total.title} <span className="quiet">{VIEWS[total.view]}</span></>,
        cells: [shown(total.top1), shown(total.top10), shown(total.top50)],
      }))} />
  );
}

const Cases = ({ group }: { group: CaseGroup }) => <ol className="cases">{group.cases.map((item) => <Case item={item} key={item.id} />)}</ol>;

/** The three first-ten counts for the new cases, as coloured plates. */
function Counts({ group }: { group: CaseGroup }) {
  const totals = group.totals.filter((total) => total.view !== "unfolded");
  return (
    <ul className="counts">
      {totals.map((total) => (
        <li key={total.method}>
          <div className={`plate count count-${total.method}`}><span>{total.top10}</span></div>
          <p className="label quiet">In the first ten, of {group.cases.length} new cases</p>
          <p>{total.title}</p>
        </li>
      ))}
    </ul>
  );
}

function Spelling({ test }: { test: SpellingTest }) {
  const percent = (value: number) => (test.count === 0 ? "0%" : shareText(value / test.count));
  return (
    <Group label={`${test.title} (${number(test.count)})`}>
      <p>{test.note}</p>
      <Table caption={test.title} head={["Method", "First", "First ten", "First fifty"]}
        rows={test.methods.map((method) => ({
          key: method.method, name: method.title, cells: [percent(method.top1), percent(method.top10), percent(method.top50)],
        }))} />
    </Group>
  );
}

function Lion({ results, group }: { results: Results; group: CaseGroup }) {
  const { rank, share, first, rank_after_each_clue: steps } = results.lion_stations;
  return (
    <>
      <p className="lead">This case is reported on its own and is never counted. It is shown two ways: among stations only, as on the Story page, and among all places.</p>
      <div className="halves lion">
        <Group label={`Among ${number(results.searched.stations)} stations`}>
          <ol className="ruled">
            {steps.map((step, index) => (
              <li key={index}><span>Rank after clue {index + 1}</span><span className="rank">{step === null ? "None" : number(step)}</span></li>
            ))}
          </ol>
          <p className="small quiet">
            {rank === null ? "The station has no rank." : `The station ends at ${number(rank)}, with ${shareText(share)} of the weight.`} First place: {first}.
          </p>
        </Group>
        <Group label={`Among ${number(results.searched.places)} places`}><Totals group={group} /></Group>
      </div>
      <Cases group={group} />
    </>
  );
}

function Report({ results }: { results: Results }) {
  const { lock, claim } = results;
  const [fresh, tuning, lion] = (["new", "tuning", "lion"] as const).map((id) => results.groups.find((group) => group.id === id));
  return (
    <>
      <div className="intro">
        <HouseMark />
        <h1>{claim.text}</h1>
        <p className="actions">
          <a className="action" href="#admit">What we must admit</a>
          <a className="action" href="#lock">When the settings were locked</a>
        </p>
      </div>
      {fresh && (
        <Section title="New cases" id="new">
          <Counts group={fresh} />
          <p className="lead">{fresh.title}. Only these count towards the sentence above. {results.hit_rule} An underlined rank is a hit in the first ten.</p>
          <Totals group={fresh} />
          <Cases group={fresh} />
        </Section>
      )}
      {tuning && (
        <Section title="Tuning cases" id="tuning">
          <p className="lead">{tuning.title}. They are not counted, because the settings were chosen with them.</p>
          <Totals group={tuning} />
          <Cases group={tuning} />
        </Section>
      )}
      {lion && <Section title={lion.title} id="lion"><Lion results={results} group={lion} /></Section>}
      <Section title="Spelling tests" id="spelling">
        <div className="halves">{results.spelling_tests.map((test) => <Spelling test={test} key={test.id} />)}</div>
      </Section>
      <Section title="How it was done" id="how">
        <div className="halves">
          <div id="lock">
            <Group label="Settings lock">
              <ul className="ruled">
                <li><span>Locked</span><span className="label">{moment(lock.time)}</span></li>
                <li><span>Commit</span><span className="label commit" title={lock.commit}>{lock.commit.slice(0, 10)}</span></li>
                <li><span>Results made</span><span className="label">{moment(results.made_at)}</span></li>
                <li><span>AI model on its own</span><span className="label">{results.ai_model}</span></li>
              </ul>
            </Group>
            <Group label="Changes after the lock">
              {results.changes_after_lock.length === 0 ? <p>None.</p> : (
                <ul className="ruled">
                  {results.changes_after_lock.map((change) => (
                    <li key={change.text}><span>{change.text}</span><span className="label">{change.date}</span></li>
                  ))}
                </ul>
              )}
            </Group>
          </div>
          <div id="admit">
            <Group label="What we must admit">
              <ul className="ruled">{results.admissions.map((text) => <li key={text}>{text}</li>)}</ul>
            </Group>
          </div>
        </div>
      </Section>
    </>
  );
}

export function ResultsPage() {
  const results = useResource(getResults);
  if (results.state === "ready") return <div className="page"><Report results={results.data} /></div>;
  return (
    <div className="page">
      <div className="intro">
        <HouseMark />
        <h1>Results</h1>
        {results.state === "loading" ? <Waiting>Loading the results.</Waiting>
          : <Trouble message={results.error} retry={results.retry} />}
      </div>
    </div>
  );
}
```

- [ ] **Step 4: Write `web/src/pages/results.css`**

Create `web/src/pages/results.css`:

```css
/* Three coloured plates with one large number each, then ruled tables and cases. */
.lead { max-width: 44em; margin-bottom: 32px; }
.rank { flex: none; font-size: var(--title); line-height: 1.2; font-variant-numeric: lining-nums tabular-nums; }
.counts { display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--gap); margin-bottom: 56px; }
.counts .label { margin: 14px 0 6px; }
.count { display: grid; place-content: center; aspect-ratio: 3 / 2; }
.count span { font-size: clamp(88px, 11vw, 160px); line-height: 1; padding-top: 0.14em; font-variant-numeric: lining-nums; }
.count-ranking { background: var(--lime); }
.count-fuzzy { background: var(--pink); }
.count-ai { background: var(--lilac); }

.table { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 9px 16px 9px 0; border-top: 1px solid var(--line); font-weight: 400; text-align: left; vertical-align: baseline; }
thead th { border-top: 0; color: var(--quiet); }
th:not(:first-child), td { padding-right: 0; padding-left: 16px; text-align: right; font-variant-numeric: lining-nums tabular-nums; white-space: nowrap; }
.group .table { margin-top: 14px; }

.cases { margin-top: 56px; }
.case { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: var(--gap); padding: 20px 0 36px; border-top: 1px solid var(--ink); }
.case h3 { margin: 0; font-size: var(--title); font-weight: 400; line-height: 1.25; }
.case .actions { margin-top: 14px; }
.case p + .small { margin-top: 6px; }
.case-clues { padding-top: 4px; }
.case-clues li + li { margin-top: 8px; }
.case .ruled > li:first-child { border-top: 0; padding-top: 0; }
.case .hit .rank { box-shadow: 0 3px 0 -1px var(--ink); }
.lion + .cases { margin-top: 40px; }
.commit { text-transform: none; }

@media (max-width: 1000px) {
  .case { grid-template-columns: minmax(0, 1fr); gap: 18px; }
}
@media (max-width: 700px) {
  .counts { grid-template-columns: 1fr; }
  th:not(:first-child), td { padding-left: 8px; }
  thead .label { font-size: 13px; letter-spacing: 0; }
}
```

- [ ] **Step 5: Add the page to the list**

Replace all of `web/src/routes.ts` with:

```ts
/** Every page, in the order of the bar. The router and the bar both use this list. */

import { AboutPage } from "./pages/About";
import { ResultsPage } from "./pages/Results";
import { StoryPage } from "./pages/Story";
import type { PageEntry } from "./ui/Frame";

export const PAGES: readonly PageEntry[] = [
  { path: "/story", title: "Story", Page: StoryPage },
  { path: "/results", title: "Results", Page: ResultsPage },
  { path: "/about", title: "About", Page: AboutPage },
];
```

- [ ] **Step 6: The gate**

Run: `npm --prefix web test -- src/pages/Results.test.tsx`
Expected: PASS

- [ ] **Step 7: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): Results page`

### Task 43: Notes and clues for the Find page

**Files:**
- Create: `web/src/pages/find/Notes.tsx`
- Create: `web/src/pages/find/Clues.tsx`
- Test: `web/src/pages/find/find.test.tsx`

**Depends on:** Task 22, Task 29, Task 30, Task 31, Task 38
**Effort:** high
**Provides:** `Notes({ find, health }) from web/src/pages/find/Notes.tsx`, `Clues({ find }) and HoursField({ hours, change, label }) from web/src/pages/find/Clues.tsx`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`, `whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts`, `MAX_VERSIONS = 5 from web/src/data/clues.ts`, `TYPED_KINDS: readonly ClueKind[] = ["name", "near", "travel", "region", "other"] from web/src/data/clues.ts`, `types from web/src/data/useFind.ts: Find`, `useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts`, `web/src/ui/tokens.css and base.css: the tokens and the shared classes`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

The notes box with its privacy warning, and the list of clues that can be corrected, removed or typed by hand. Their styles come with the page in Task 44.

- **The privacy warning is beside the notes in every state.** It is never closed, folded or hidden. A test guards this.
- A clue of kind `guess` is labelled as a guess by the model that read the notes. Do not say that it is the model on the Results page.
- Whenever the AI reader cannot be used, the page says that typing still works.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
getExamples(signal?: AbortSignal): Promise<Example[]> from web/src/data/api.ts
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts
MAX_VERSIONS = 5 from web/src/data/clues.ts
TYPED_KINDS: readonly ClueKind[] = ["name", "near", "travel", "region", "other"] from web/src/data/clues.ts
types from web/src/data/useFind.ts: Find
useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts
web/src/ui/tokens.css and base.css: the tokens and the shared classes
```

- [ ] **Step 1: Write the failing test**

Create `web/src/pages/find/find.test.tsx`:

```tsx
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { CLUE, SHORTLIST, fakeServer } from "../../data/testing";
import type { Clue, Health } from "../../data/types";
import type { Find } from "../../data/useFind";
import { Clues, HoursField, useOf } from "./Clues";
import { Notes, readingText } from "./Notes";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const HEALTH: Health = { ready: true, ai: true, max_notes: 20, daily_limit: 300 };
const find = (change: Partial<Find> = {}): Find => ({
  notes: "", setNotes: vi.fn(), read: vi.fn(async () => undefined), reading: false, readError: null, found: null, dropped: null,
  leftToday: null, clues: [], canAdd: true, add: vi.fn(), change: vi.fn(), remove: vi.fn(), shortlist: null, ranking: false,
  rankError: null, retryRank: vi.fn(), question: null, answer: vi.fn(), skip: vi.fn(), clear: vi.fn(), ...change,
});
const EXAMPLES = [{ id: "hi", language: "Hindi", label: "Not checked by a Hindi speaker", text: "नमस्ते" }];

test("the privacy warning is always beside the notes, in every state", () => {
  fakeServer({ examples: EXAMPLES });
  for (const change of [{}, { reading: true }, { readError: "Limit reached." }, { found: 0 }]) {
    render(<Notes find={find(change)} health={HEALTH} />);
    expect(document.body.textContent).toContain("These notes go to an outside AI model. Please leave out people’s names.");
    cleanup();
  }
});

test("an example shows its label, and notes that are too long cannot be sent", async () => {
  fakeServer({ examples: EXAMPLES });
  const state = find({ notes: "नमस्ते" });
  const { rerender } = render(<Notes find={state} health={HEALTH} />);
  fireEvent.click(await screen.findByRole("button", { name: "Hindi" }));
  expect(state.setNotes).toHaveBeenCalledWith("नमस्ते");
  expect(document.body.textContent).toContain("Not checked by a Hindi speaker");
  fireEvent.click(screen.getByRole("button", { name: "Read the notes" }));
  expect(state.read).toHaveBeenCalledOnce();
  rerender(<Notes find={find({ notes: "x".repeat(21) })} health={HEALTH} />);
  expect(screen.getByRole("button", { name: "Read the notes" })).toHaveProperty("disabled", true);
  expect(document.body.textContent).toContain("type the clues by hand below");
});

test("when the AI reader is off, the page says that typing still works", () => {
  fakeServer({ examples: EXAMPLES });
  render(<Notes find={find({ notes: "text" })} health={{ ...HEALTH, ai: false }} />);
  expect(document.body.textContent).toContain("You can still type clues by hand");
  expect(screen.getByRole("button", { name: "Read the notes" })).toHaveProperty("disabled", true);
});

test("the last reading is described", () => {
  expect(readingText({ found: null, dropped: null, leftToday: null })).toBeNull();
  expect(readingText({ found: 0, dropped: 2, leftToday: 1 })).toBe(
    "No clues were found in the notes. You can add them by hand below. 2 clues left out, because the words were not in the notes. 1 AI call left today for all visitors.");
});

test("every clue says whether it is used", () => {
  const spoken: Clue = { ...CLUE, id: "c9", kind: "other", names: ["Uplandic"] };
  expect(useOf(CLUE, SHORTLIST)).toBe("Used");
  expect(useOf(spoken, SHORTLIST)).toBe("Not used. Kept as a note only.");
  expect(useOf({ ...CLUE, names: [""] }, SHORTLIST)).toBe("Not used yet. Add a name.");
  expect(useOf(CLUE, { ...SHORTLIST, used: [], unused: [{ clue_id: "c1", reason: "No match." }] })).toBe("Not used. No match.");
  expect(useOf(CLUE, null)).toBe("Waiting to be ranked");
});

test("clues can be corrected, extended, removed and added", () => {
  const state = find({ clues: [CLUE] });
  render(<Clues find={state} />);
  expect(document.body.textContent).toContain("“the village is Tamsole”");
  fireEvent.change(screen.getByRole("textbox", { name: "Name, as it was said" }), { target: { value: "Tamsal" } });
  expect(state.change).toHaveBeenLastCalledWith("c1", { names: ["Tamsal"] });
  fireEvent.click(screen.getByRole("button", { name: "Add another version" }));
  expect(state.change).toHaveBeenLastCalledWith("c1", { names: ["Tamsole", ""] });
  fireEvent.change(screen.getByRole("combobox", { name: "Kind of clue" }), { target: { value: "near" } });
  expect(state.change).toHaveBeenLastCalledWith("c1", { kind: "near" });
  fireEvent.click(screen.getByRole("button", { name: /^Remove clue/ }));
  expect(state.remove).toHaveBeenCalledWith("c1");
  fireEvent.click(screen.getByRole("button", { name: "A train ride" }));
  expect(state.add).toHaveBeenCalledWith("travel");
});

test("the AI's guess is labelled and cannot be edited", () => {
  render(<Clues find={find({ clues: [{ id: "ai-guess", kind: "guess", names: ["Tamsol, Eastdist, Upland"], hours: null, quote: "" }] })} />);
  expect(document.body.textContent).toContain("Guessed by the AI model that read the notes");
  expect(screen.queryByRole("textbox")).toBeNull();
});

test("hours can be typed with a comma, and an unfinished number stays in the box", () => {
  const change = vi.fn();
  render(<HoursField hours={null} change={change} label="Hours" />);
  const box = screen.getByRole("textbox", { name: "Hours" });
  fireEvent.change(box, { target: { value: "1,5" } });
  expect(change).toHaveBeenLastCalledWith(1.5);
  expect(box).toHaveProperty("value", "1,5");
  fireEvent.change(box, { target: { value: "" } });
  expect(change).toHaveBeenLastCalledWith(null);
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/pages/find/find.test.tsx`
Expected: FAIL. The message contains `Cannot find module './Clues'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/pages/find/Notes.tsx`**

Create `web/src/pages/find/Notes.tsx`:

```tsx
/** The notes box, with the privacy warning always beside it. */

import { getExamples } from "../../data/api";
import type { Health } from "../../data/types";
import type { Find } from "../../data/useFind";
import { useResource } from "../../data/useResource";

const LIMIT = 4000; // used until the server has told us its own limit

const count = (value: number, thing: string) => `${value.toLocaleString("en-GB")} ${thing}${value === 1 ? "" : "s"}`;

/** What happened when the notes were last read, in one or two sentences. */
export function readingText({ found, dropped, leftToday }: Pick<Find, "found" | "dropped" | "leftToday">): string | null {
  if (found === null) return null;
  const parts = [found === 0 ? "No clues were found in the notes. You can add them by hand below." : `${count(found, "clue")} found.`];
  if (dropped) parts.push(`${count(dropped, "clue")} left out, because the words were not in the notes.`);
  if (leftToday !== null) parts.push(`${count(leftToday, "AI call")} left today for all visitors.`);
  return parts.join(" ");
}

export function Notes({ find, health }: { find: Find; health: Health | null }) {
  const examples = useResource(getExamples);
  const limit = health?.max_notes ?? LIMIT;
  const tooLong = find.notes.length > limit;
  const off = health !== null && !health.ai;
  const blocked = off || tooLong || find.reading || find.notes.trim() === "";
  const loaded = examples.data?.find((example) => example.text === find.notes);
  const said = readingText(find);

  return (
    <div className="feature notes">
      <div className="plate notes-plate">
        <label className="label" htmlFor="notes">Interview notes</label>
        <textarea id="notes" value={find.notes} onChange={(event) => find.setNotes(event.target.value)}
          aria-describedby="notes-warning notes-size" aria-invalid={tooLong} spellCheck={false} autoComplete="off"
          placeholder="Paste what the person remembers: a place name, a river, a train ride." />
        <p className={`label ${tooLong ? "problem" : "quiet"}`} id="notes-size">
          {find.notes.length.toLocaleString("en-GB")} of {limit.toLocaleString("en-GB")} characters
        </p>
      </div>
      <div className="caption">
        <div id="notes-warning">
          <p className="over">Before you paste</p>
          <h3>These notes go to an outside AI model. Please leave out people’s names.</h3>
        </div>
        <p>We do not store the notes. You can also skip this step and type the clues by hand.</p>
        <div className="actions">
          <button className="action action-main" type="button" disabled={blocked} onClick={() => void find.read()}>
            {find.reading ? "Reading" : "Read the notes"}
          </button>
          <button className="action" type="button" onClick={find.clear}>Clear everything</button>
        </div>
        <div aria-live="polite">
          {off && <p className="problem">The AI reader is off. You can still type clues by hand below.</p>}
          {tooLong && <p className="problem">The notes are too long. Shorten them, or type the clues by hand below.</p>}
          {find.reading && <p className="quiet">Reading the notes. This can take half a minute.</p>}
          {find.readError && <p className="problem">{find.readError}</p>}
          {said && <p className="quiet">{said}</p>}
        </div>
        {examples.data && (
          <div>
            <p className="label quiet">Or load an example</p>
            <div className="actions examples">
              {examples.data.map((example) => (
                <button className="action" type="button" key={example.id} onClick={() => find.setNotes(example.text)}>{example.language}</button>
              ))}
            </div>
            {loaded && <p className="small quiet">{loaded.label}.</p>}
          </div>
        )}
      </div>
    </div>
  );
}
```

- [ ] **Step 4: Write `web/src/pages/find/Clues.tsx`**

Create `web/src/pages/find/Clues.tsx`:

```tsx
/** The list of clues. Every clue can be corrected or removed, and new ones can be typed. */

import { useEffect, useId, useState } from "react";
import { MAX_VERSIONS, TYPED_KINDS, whatIsMissing } from "../../data/clues";
import type { Clue, ClueKind, Shortlist } from "../../data/types";
import type { Find } from "../../data/useFind";

export const KINDS: Record<ClueKind, string> = {
  name: "Name of the place", near: "Near a place, river or hill", travel: "Train ride to a city",
  region: "District or state", guess: "AI guess", other: "Other detail",
};
const ADD: [ClueKind, string][] = [
  ["name", "A name"], ["near", "Something nearby"], ["travel", "A train ride"], ["region", "A district or state"],
];

/** Whether the ranking uses a clue, in words. */
export function useOf(clue: Clue, shortlist: Shortlist | null): string {
  if (clue.kind === "other") return "Not used. Kept as a note only.";
  const missing = whatIsMissing(clue);
  if (missing !== null) return `Not used yet. ${missing}`;
  const unused = shortlist?.unused.find((item) => item.clue_id === clue.id);
  if (unused) return `Not used. ${unused.reason}`;
  return shortlist?.used.includes(clue.id) ? "Used" : "Waiting to be ranked";
}

const readHours = (text: string) => (text.trim() === "" ? null : Number(text.trim().replace(",", ".")));

export function HoursField({ hours, change, label }: { hours: number | null; change: (hours: number | null) => void; label: string }) {
  const id = useId();
  const [text, setText] = useState(hours === null ? "" : String(hours));
  useEffect(() => {
    setText((old) => (Object.is(readHours(old), hours) ? old : hours === null ? "" : String(hours)));
  }, [hours]);
  return (
    <div className="field-box field-hours">
      <label className="label quiet" htmlFor={id}>{label}</label>
      <input id={id} inputMode="decimal" autoComplete="off" value={text}
        onChange={(event) => { setText(event.target.value); change(readHours(event.target.value)); }} />
    </div>
  );
}

function ClueRow({ clue, find }: { clue: Clue; find: Find }) {
  const id = useId();
  const names = clue.names.length === 0 ? [""] : clue.names;
  const setName = (index: number, name: string) => find.change(clue.id, { names: names.map((old, at) => (at === index ? name : old)) });
  const nameLabel = clue.kind === "travel" ? "City" : clue.kind === "other" ? "Detail" : "Name, as it was said";
  return (
    <li className="clue">
      <div>
        {clue.kind === "guess" ? <h3>{KINDS.guess}</h3> : (
          <>
            <label className="hidden" htmlFor={id}>Kind of clue</label>
            <select id={id} value={clue.kind} onChange={(event) => find.change(clue.id, { kind: event.target.value as ClueKind })}>
              {TYPED_KINDS.map((kind) => <option key={kind} value={kind}>{KINDS[kind]}</option>)}
            </select>
          </>
        )}
        {clue.quote && <p className="small quiet quote">“{clue.quote}”</p>}
        {clue.kind === "guess" && <p className="small quiet">Guessed by the AI model that read the notes. It counts only as a weak clue.</p>}
      </div>
      <div className="clue-fields">
        {clue.kind === "guess" ? <ul>{names.map((name) => <li key={name}>{name}</li>)}</ul> : (
          <>
            {names.map((name, index) => (
              <div className="field-box" key={index}>
                <label className="label quiet" htmlFor={`${id}-${index}`}>{index === 0 ? nameLabel : "Or"}</label>
                <input id={`${id}-${index}`} maxLength={120} autoComplete="off" spellCheck={false} value={name}
                  onChange={(event) => setName(index, event.target.value)} />
              </div>
            ))}
            {(clue.kind === "near" || clue.kind === "travel") && (
              <HoursField hours={clue.hours} change={(hours) => find.change(clue.id, { hours })}
                label={clue.kind === "travel" ? "Hours" : "Hours away, if known"} />
            )}
            {clue.kind !== "other" && clue.kind !== "travel" && names.length < MAX_VERSIONS && (
              <button className="action" type="button" onClick={() => find.change(clue.id, { names: [...names, ""] })}>Add another version</button>
            )}
          </>
        )}
      </div>
      <div className="clue-end">
        <p className="small quiet">{useOf(clue, find.shortlist)}</p>
        <button className="action" type="button" onClick={() => find.remove(clue.id)}
          aria-label={`Remove clue: ${KINDS[clue.kind]} ${names.join(", ")}`}>Remove</button>
      </div>
    </li>
  );
}

export function Clues({ find }: { find: Find }) {
  return (
    <>
      {find.clues.length === 0 && <p className="quiet clues-none">No clues yet. Read some notes, or add a clue by hand.</p>}
      <ul className="clues">{find.clues.map((clue) => <ClueRow clue={clue} find={find} key={clue.id} />)}</ul>
      <div className="actions" role="group" aria-label="Add a clue by hand">
        <span className="label quiet">Add by hand</span>
        {ADD.map(([kind, text]) => (
          <button className="action" type="button" key={kind} disabled={!find.canAdd} onClick={() => find.add(kind)}>{text}</button>
        ))}
        {!find.canAdd && <p className="small quiet">That is the most clues you can type. Remove one to add another.</p>}
      </div>
    </>
  );
}
```

- [ ] **Step 5: The gate**

Run: `npm --prefix web test -- src/pages/find/find.test.tsx`
Expected: PASS

- [ ] **Step 6: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): notes and clues for the Find page`

### Task 44: The shortlist and the Find page

**Files:**
- Create: `web/src/pages/find/Places.tsx`
- Create: `web/src/pages/Find.tsx`
- Create: `web/src/pages/find.css`
- Modify: `web/src/routes.ts`
- Test: `web/src/pages/Find.test.tsx`

**Depends on:** Task 22, Task 29, Task 30, Task 31, Task 38, Task 39, Task 40, Task 42, Task 43
**Effort:** high
**Provides:** `FindPage() from web/src/pages/Find.tsx, in PAGES at /`, `web/src/pages/find.css`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts`, `getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`, `shareText(share: number): string from web/src/data/words.ts`, `placeText(place: Place): string from web/src/data/words.ts`, `positionText(place: Place): string | null from web/src/data/words.ts`, `useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts`, `useFind(): Find from web/src/data/useFind.ts`, `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx`, `CONTACT_RULE: string and NOT_AN_ANSWER: string from web/src/ui/parts.tsx`, `PAGES: readonly PageEntry[] from web/src/routes.ts`, `Pin { key: string; lat: number; lon: number; text: string; kind: "ring" | "number"; side?: "left" | "right" } from web/src/ui/DotField.tsx`, `DotField({ stations, weights?, pins?, label, children? }) from web/src/ui/DotField.tsx`, `ResultsPage() from web/src/pages/Results.tsx, in PAGES at /results`, `Notes({ find, health }) from web/src/pages/find/Notes.tsx`, `Clues({ find }) and HoursField({ hours, change, label }) from web/src/pages/find/Clues.tsx`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

Puts the page together: notes, clues, the red plate with the ten lead places numbered, and the list whose lines open to show their evidence.

- "This is a shortlist, not an answer" and the contact rule stand under every list (safety rules 4 and 8).
- A place whose position is not exact says so in the list. A place without a position gets no number on the plate.
- While a newer ranking is on its way, the old list is dimmed and the page says that it is old.
- The tests print `Not implemented: HTMLCanvasElement's getContext()`. That is only a notice: the test browser cannot draw.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
getHealth(signal?: AbortSignal): Promise<Health> from web/src/data/api.ts
getStations(signal?: AbortSignal): Promise<Stations> from web/src/data/api.ts
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
shareText(share: number): string from web/src/data/words.ts
placeText(place: Place): string from web/src/data/words.ts
positionText(place: Place): string | null from web/src/data/words.ts
useResource<T>(load: (signal: AbortSignal) => Promise<T>): Resource<T> from web/src/data/useResource.ts
useFind(): Find from web/src/data/useFind.ts
web/src/ui/tokens.css and base.css: the tokens and the shared classes
HouseMark(), Section({ title, id, children }), Group({ label, children }), Waiting({ children }), Trouble({ message, retry? }) and EvidenceList({ evidence }) from web/src/ui/parts.tsx
CONTACT_RULE: string and NOT_AN_ANSWER: string from web/src/ui/parts.tsx
PAGES: readonly PageEntry[] from web/src/routes.ts
Pin { key: string; lat: number; lon: number; text: string; kind: "ring" | "number"; side?: "left" | "right" } from web/src/ui/DotField.tsx
DotField({ stations, weights?, pins?, label, children? }) from web/src/ui/DotField.tsx
ResultsPage() from web/src/pages/Results.tsx, in PAGES at /results
Notes({ find, health }) from web/src/pages/find/Notes.tsx
Clues({ find }) and HoursField({ hours, change, label }) from web/src/pages/find/Clues.tsx
```

- [ ] **Step 1: Write the failing test**

Create `web/src/pages/Find.test.tsx`:

```tsx
import { cleanup, configure, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { PLACE, SHORTLIST, STATIONS, fakeServer } from "../data/testing";
import { FindPage, pinsOf } from "./Find";

configure({ asyncUtilTimeout: 4000 }); // slow computers
const HEALTH = { ready: true, ai: false, max_notes: 4000, daily_limit: 300 };
const LINE = SHORTLIST.lines[0]!;
const NEAR = { ...PLACE, id: 9, name: "Tamsola", position: "sub-district" as const };
const LIST = { ...SHORTLIST, next_question: null, too_little: "Add another clue.", lines: [
  { ...LINE, folded: [{ place: NEAR, evidence: LINE.evidence }], folded_count: 3 },
  { ...LINE, place: { ...NEAR, id: 10, lat: null, lon: null, position: "unknown" as const } }] };

beforeEach(() => vi.stubGlobal("matchMedia", () => ({ matches: true })));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const open = (answers: Record<string, unknown>) => {
  const sent = fakeServer({ health: HEALTH, stations: STATIONS, examples: [], rank: LIST, ...answers });
  render(<MemoryRouter><FindPage /></MemoryRouter>);
  return sent;
};
const typeName = (name: string) => {
  fireEvent.click(screen.getByRole("button", { name: "A name" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Name, as it was said" }), { target: { value: name } });
};

test("a typed clue gives a list with evidence, marks and the rules, without the AI", async () => {
  const sent = open({});
  expect(document.body.textContent).toContain("as soon as there is one clue");
  typeName("Tamsole");
  await screen.findByText("14 places searched. Share of the weight on the right");
  const text = document.body.textContent ?? "";
  for (const words of ["“Tamsol” sounds close to “Tamsole”.", "40%", "Position known only to its sub-district.", "Position not known.",
    "And 2 more.", "Add another clue.", "This is a shortlist, not an answer.", "Child Welfare Committee"]) {
    expect(text).toContain(words);
  }
  expect(sent.map((request) => request.path)).not.toContain("read-notes");
});

test("a failed ranking shows the message and can be tried again", async () => {
  let down = true;
  open({ rank: () => (down ? [503, { error: { code: "loading", message: "Still loading." } }] : LIST) });
  typeName("Tamsole");
  await screen.findByText("Still loading.");
  down = false;
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  await screen.findByText(/14 places searched/);
});

test("a server that is still starting, or cannot be reached, is reported", async () => {
  open({ health: { ...HEALTH, ready: false } });
  await screen.findByText(/still loading its place data/);
  cleanup();
  open({ health: new TypeError("down"), stations: new TypeError("down") });
  await waitFor(() => expect(screen.getAllByRole("alert").length).toBeGreaterThanOrEqual(2));
});

test("places without a position get no number on the plate, and the first line is drawn last", () => {
  expect(pinsOf(LIST).map((pin) => pin.text)).toEqual(["1"]);
  expect(pinsOf({ ...LIST, lines: [LINE, { ...LINE, place: NEAR }] }).map((pin) => pin.text)).toEqual(["2", "1"]);
  expect(pinsOf(null)).toEqual([]);
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/pages/Find.test.tsx`
Expected: FAIL. The message contains `Cannot find module './Find'`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/pages/find/Places.tsx`**

Create `web/src/pages/find/Places.tsx`:

```tsx
/** The shortlist: up to ten lines, each of which opens to show its evidence. */

import type { FoldedPlace, Line, Shortlist } from "../../data/types";
import { placeText, positionText, shareText } from "../../data/words";
import { CONTACT_RULE, EvidenceList, NOT_AN_ANSWER } from "../../ui/parts";

function Folded({ item }: { item: FoldedPlace }) {
  const rough = positionText(item.place);
  return (
    <details>
      <summary>{placeText(item.place)}{rough && <span className="small quiet"> {rough}</span>}</summary>
      <EvidenceList evidence={item.evidence} />
    </details>
  );
}

function PlaceLine({ line, number }: { line: Line; number: number }) {
  const { place, folded, folded_count: all } = line;
  const rough = positionText(place);
  const region = [place.sub_district, place.district, place.state].filter(Boolean).join(", ");
  return (
    <li>
      <details className="line">
        <summary>
          <span className="label">{number}</span>
          <span>
            {place.name}
            <br /><span className="quiet">{region || "District not known"}</span>
            {rough && <><br /><span className="small quiet">{rough}</span></>}
          </span>
          <span className="label quiet">{shareText(line.share)}</span>
        </summary>
        <div className="line-body">
          <EvidenceList evidence={line.evidence} />
          {folded.length > 0 && (
            <div className="folded">
              <p className="label quiet">Close by, with a similar name</p>
              {folded.map((item) => <Folded item={item} key={item.place.id} />)}
              {all > folded.length && <p className="small quiet">And {all - folded.length} more.</p>}
            </div>
          )}
        </div>
      </details>
    </li>
  );
}

export function Places({ shortlist, old }: { shortlist: Shortlist; old: boolean }) {
  return (
    <div className={old ? "places places-old" : "places"} aria-busy={old}>
      <p className="label quiet">{shortlist.searched.toLocaleString("en-GB")} places searched. Share of the weight on the right</p>
      <ol>{shortlist.lines.map((line, index) => <PlaceLine line={line} number={index + 1} key={line.place.id} />)}</ol>
      <p>{NOT_AN_ANSWER}</p>
      <p>{CONTACT_RULE}</p>
    </div>
  );
}
```

- [ ] **Step 4: Write `web/src/pages/Find.tsx`**

Create `web/src/pages/Find.tsx`:

```tsx
/** The Find page: notes, then clues, then a shortlist of places to call. */

import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router";
import { getHealth, getStations } from "../data/api";
import type { Shortlist } from "../data/types";
import { useFind } from "../data/useFind";
import { useResource } from "../data/useResource";
import { DotField, type Pin } from "../ui/DotField";
import { HouseMark, Section, Trouble } from "../ui/parts";
import { Clues } from "./find/Clues";
import { Notes } from "./find/Notes";
import { Places } from "./find/Places";
import "./find.css";

const CHECK_AGAIN_MS = 3000;

/** The server's state. While it is still loading its data, it is asked again every few seconds. */
function useHealth() {
  const { data, error, retry } = useResource(getHealth);
  const [health, setHealth] = useState(data);
  useEffect(() => {
    if (data === null) return;
    setHealth(data);
    if (data.ready) return;
    const timer = setTimeout(retry, CHECK_AGAIN_MS);
    return () => clearTimeout(timer);
  }, [data, retry]);
  return { health, error, retry };
}

/** The lead place of each line, numbered. The first is last in the list, so that it is drawn on top. */
export function pinsOf(shortlist: Shortlist | null): Pin[] {
  const pins: Pin[] = [];
  shortlist?.lines.forEach(({ place }, index) => {
    if (place.lat === null || place.lon === null) return;
    pins.push({ key: String(place.id), lat: place.lat, lon: place.lon, text: String(index + 1), kind: "number" });
  });
  return pins.reverse();
}

export function FindPage() {
  const find = useFind();
  const stations = useResource(getStations);
  const { health, error, retry } = useHealth();
  const { shortlist, ranking } = find;
  const pins = useMemo(() => pinsOf(shortlist), [shortlist]);

  return (
    <div className="page find">
      <div className="intro">
        <HouseMark />
        <h1>Turn the few things a lost person remembers into places to call.</h1>
        <p className="actions">
          <Link className="action" to="/story">See the story</Link>
          <Link className="action" to="/results">See the results</Link>
        </p>
        {error && <Trouble message={error} retry={retry} />}
        {health && !health.ready && <p className="quiet" role="status">The server is still loading its place data. You can start; the first list may take a little longer.</p>}
      </div>
      <Section title="Notes" id="notes-title"><Notes find={find} health={health} /></Section>
      <Section title="Clues" id="clues-title"><Clues find={find} /></Section>
      <Section title="Places to call" id="places-title">
        <div className="halves">
          <div className="find-side">
            <DotField stations={stations.data} pins={pins}
              label={`Railway stations in India as dots, with ${pins.length} numbered places from the list.`}>
              {stations.error && <div className="empty"><Trouble message={stations.error} retry={stations.retry} /></div>}
              <p className="note label"><span>Dots are railway stations</span><span>Numbers are lines in the list</span></p>
            </DotField>
          </div>
          <div>
            <div aria-live="polite">
              {ranking && <p className="quiet">Ranking the places.{shortlist && " The list below is from before your last change."}</p>}
              {shortlist?.too_little && <p className="plate thin">{shortlist.too_little}</p>}
            </div>
            {find.rankError && <Trouble message={find.rankError} retry={find.retryRank} />}
            {shortlist && <Places shortlist={shortlist} old={ranking} />}
            {!shortlist && !ranking && !find.rankError && <p className="quiet">The list appears here as soon as there is one clue.</p>}
          </div>
        </div>
      </Section>
    </div>
  );
}
```

- [ ] **Step 5: Write `web/src/pages/find.css`**

Create `web/src/pages/find.css`:

```css
/* Notes on a pale plate, ruled clues, then the red plate beside the ruled shortlist. */
.notes { align-items: stretch; }
.notes .caption { align-self: center; }
.notes-plate { display: flex; flex-direction: column; min-height: 420px; padding: 24px; background: var(--sage); }
.notes-plate:focus-within { box-shadow: inset 0 0 0 2px var(--ink); }
.notes-plate textarea { flex: 1; width: 100%; margin: 14px 0; padding: 0; border: 0; outline: 0; background: none; resize: none; font-size: var(--title); line-height: 1.45; }
.notes-plate textarea::placeholder { color: var(--quiet); opacity: 1; }
.notes-plate .quiet, .notes-plate textarea::placeholder { color: #5c5c5c; }
.examples { margin: 10px 0; }

.clues-none { margin-bottom: 28px; }
.clue { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: var(--gap); padding: 20px 0 28px; border-top: 1px solid var(--line); }
.clue h3 { font-size: var(--body); }
.clue select { max-width: 100%; margin-left: -4px; padding: 0 0 2px; border: 0; border-bottom: 1px solid var(--field); background: none; cursor: pointer; }
.quote { margin-top: 10px; }
.clue-fields { display: grid; gap: 14px; justify-items: start; }
.clue-end { display: flex; justify-content: space-between; align-items: baseline; gap: 20px; }
.clues + .actions { padding-top: 24px; border-top: 1px solid var(--line); }
.field-box { width: 100%; }
.field-box .label { display: block; }
.field-box input { width: 100%; padding: 4px 0; border: 0; border-bottom: 1px solid var(--field); background: none; }
.field-hours input { max-width: 6em; }

.find-side { position: sticky; top: calc(var(--bar) + 20px); display: grid; gap: 20px; }
.find-side .dots { height: min(620px, calc(100svh - var(--bar) - 60px)); }
.thin { margin-bottom: 24px; padding: 16px 20px; background: var(--amber); }
.places > ol { margin: 14px 0 28px; }
.places > p + p { margin-top: 14px; }
.places-old { opacity: 0.5; }
.places > ol > li { border-top: 1px solid var(--line); }
.line summary { display: grid; grid-template-columns: 28px 1fr auto; gap: 12px; align-items: baseline; padding: 10px 0; list-style: none; cursor: pointer; transition: opacity var(--quick); }
.line summary::-webkit-details-marker { display: none; }
.line > summary:hover { opacity: 0.6; }
.line[open] > summary > span:nth-child(2) { text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 3px; }
.line[open] > summary .quiet { display: inline-block; text-decoration: none; }
.line-body { padding: 4px 0 24px 40px; }
.evidence li { display: grid; grid-template-columns: 104px 1fr; gap: 12px; align-items: baseline; }
.evidence li + li { margin-top: 8px; }
.folded { margin-top: 22px; }
.folded details { margin-top: 8px; }
.folded summary { display: list-item; padding: 0; list-style: disclosure-closed inside; }
.folded details[open] > summary { list-style-type: disclosure-open; }
.folded .evidence { padding: 10px 0 10px 20px; }

@media (max-width: 1000px) {
  .find-side { position: static; }
  .find-side .dots { height: min(56svh, 100vw); min-height: 320px; }
  .clue { grid-template-columns: minmax(0, 1fr); gap: 16px; }
}
@media (max-width: 700px) {
  .notes-plate { min-height: 340px; padding: 18px; }
  .notes-plate textarea { font-size: 20px; }
  .line-body { padding-left: 0; }
}
```

- [ ] **Step 6: Add the page to the list**

Replace all of `web/src/routes.ts` with:

```ts
/** Every page, in the order of the bar. The router and the bar both use this list. */

import { AboutPage } from "./pages/About";
import { FindPage } from "./pages/Find";
import { ResultsPage } from "./pages/Results";
import { StoryPage } from "./pages/Story";
import type { PageEntry } from "./ui/Frame";

export const PAGES: readonly PageEntry[] = [
  { path: "/", title: "Find", Page: FindPage },
  { path: "/story", title: "Story", Page: StoryPage },
  { path: "/results", title: "Results", Page: ResultsPage },
  { path: "/about", title: "About", Page: AboutPage },
];
```

- [ ] **Step 7: The gate**

Run: `npm --prefix web test -- src/pages/Find.test.tsx`
Expected: PASS

- [ ] **Step 8: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): shortlist and Find page`

### Task 45: Ask this next

**Files:**
- Create: `web/src/pages/find/AskNext.tsx`
- Modify: `web/src/pages/Find.tsx`
- Modify: `web/src/pages/find.css`
- Test: `web/src/pages/find/AskNext.test.tsx`

**Depends on:** Task 22, Task 29, Task 30, Task 31, Task 38, Task 43, Task 44
**Effort:** medium
**Provides:** `AskNext({ find, question }) from web/src/pages/find/AskNext.tsx`
**Requires:** `types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results`, `fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts`, `whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts`, `types from web/src/data/useFind.ts: Find`, `web/src/ui/tokens.css and base.css: the tokens and the shared classes`, `Clues({ find }) and HoursField({ hours, change, label }) from web/src/pages/find/Clues.tsx`, `FindPage() from web/src/pages/Find.tsx, in PAGES at /`, `web/src/pages/find.css`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

The next question on an amber plate below the dots. The answer becomes a clue and the list is ranked again.

- The question and its reason are shown word for word. They come from code on the server, not from the AI.
- The tests print `Not implemented: HTMLCanvasElement's getContext()`. That is only a notice: the test browser cannot draw.

From earlier tasks, ready to use:

```text
types from web/src/data/types.ts: ClueKind, Scope, QuestionId, Clue, Place, Evidence, FoldedPlace, Line, NextQuestion, Shortlist, Stations, Health, NotesReading, Example, Story, Method, MethodRanks, CaseResult, GroupTotal, CaseGroup, SpellingTest, Results
fakeServer(answers: Record<string, unknown>): Sent[] and the invented CLUE, PLACE, SHORTLIST, STATIONS and STORY from web/src/data/testing.ts
whatIsMissing(clue: Clue): string | null from web/src/data/clues.ts
types from web/src/data/useFind.ts: Find
web/src/ui/tokens.css and base.css: the tokens and the shared classes
Clues({ find }) and HoursField({ hours, change, label }) from web/src/pages/find/Clues.tsx
FindPage() from web/src/pages/Find.tsx, in PAGES at /
web/src/pages/find.css
```

- [ ] **Step 1: Write the failing test**

Create `web/src/pages/find/AskNext.test.tsx`:

```tsx
import { cleanup, configure, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { SHORTLIST, STATIONS, fakeServer } from "../../data/testing";
import { FindPage } from "../Find";

beforeEach(() => vi.stubGlobal("matchMedia", () => ({ matches: true })));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

configure({ asyncUtilTimeout: 4000 }); // slow computers
const TRAIN = { id: "train", text: "Did you travel by train?", answer_kind: "travel", why: "The hours differ." };

async function open() {
  const sent = fakeServer({
    health: { ready: true, ai: false, max_notes: 4000, daily_limit: 300 }, stations: STATIONS, examples: [],
    rank: (body: unknown) => ({ ...SHORTLIST, next_question: (body as { asked: string[] }).asked.includes("town") ? TRAIN : SHORTLIST.next_question }),
  });
  render(<MemoryRouter><FindPage /></MemoryRouter>);
  fireEvent.click(screen.getByRole("button", { name: "A name" }));
  fireEvent.change(screen.getByRole("textbox", { name: "Name, as it was said" }), { target: { value: "Tamsole" } });
  await screen.findByRole("heading", { name: "What was the nearest big town or market called?" });
  return sent;
}
const inAsk = (name: string) => document.querySelector<HTMLInputElement>(`.ask input[id="${[...document.querySelectorAll<HTMLLabelElement>(".ask label")].find((label) => label.textContent === name)?.htmlFor}"]`)!;

test("an answer becomes a clue, and the next question follows", async () => {
  const sent = await open();
  fireEvent.click(screen.getByRole("button", { name: "Add this clue" }));
  expect(screen.getByRole("alert").textContent).toBe("Add a name.");
  fireEvent.change(inAsk("Name, as it was said"), { target: { value: "Birpat" } });
  fireEvent.click(screen.getByRole("button", { name: "Add this clue" }));
  await screen.findByRole("heading", { name: "Did you travel by train?" });
  const last = sent.filter((request) => request.path === "rank").at(-1);
  expect(last?.body).toMatchObject({ asked: ["town"], clues: [{ kind: "name" }, { kind: "near", names: ["Birpat"] }] });
  fireEvent.change(inAsk("City"), { target: { value: "Kolvihar" } });
  fireEvent.click(screen.getByRole("button", { name: "Add this clue" }));
  expect(screen.getByRole("alert").textContent).toBe("Add how many hours it took.");
});

test("a question can be skipped without adding a clue", async () => {
  const sent = await open();
  fireEvent.click(screen.getByRole("button", { name: "Not known, skip" }));
  await waitFor(() => expect(sent.at(-1)?.body).toMatchObject({ asked: ["town"], clues: [{ kind: "name" }] }));
});
```

- [ ] **Step 2: Run it to see it fail**

Run: `npm --prefix web test -- src/pages/find/AskNext.test.tsx`
Expected: FAIL. The message contains `Unable to find role="heading"`.

If `web/node_modules` is missing, first run `npm --prefix web ci`.

- [ ] **Step 3: Write `web/src/pages/find/AskNext.tsx`**

Create `web/src/pages/find/AskNext.tsx`:

```tsx
/** The one question that would help most now. The answer becomes a clue. Code picks the question, not the AI. */

import { useId, useState, type FormEvent } from "react";
import { whatIsMissing } from "../../data/clues";
import type { NextQuestion } from "../../data/types";
import type { Find } from "../../data/useFind";
import { HoursField } from "./Clues";

const LABEL: Record<NextQuestion["answer_kind"], string> = {
  near: "Name, as it was said", region: "District or state, as it was said", travel: "City",
};

export function AskNext({ find, question }: { find: Find; question: NextQuestion }) {
  const id = useId();
  const [name, setName] = useState("");
  const [hours, setHours] = useState<number | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const timed = question.answer_kind !== "region";

  const send = (event: FormEvent) => {
    event.preventDefault();
    const missing = whatIsMissing({ id: "new", kind: question.answer_kind, names: [name], hours: timed ? hours : null, quote: "" });
    setProblem(missing);
    if (missing === null) find.answer([name.trim()], timed ? hours : null);
  };

  return (
    <section className="plate ask" aria-labelledby={`${id}-question`}>
      <p className="label">Ask this next</p>
      <h3 id={`${id}-question`}>{question.text}</h3>
      <p className="small quiet">{question.why}</p>
      {find.canAdd ? (
        <form onSubmit={send} noValidate>
          <div className="field-box">
            <label className="label quiet" htmlFor={`${id}-name`}>{LABEL[question.answer_kind]}</label>
            <input id={`${id}-name`} maxLength={120} autoComplete="off" spellCheck={false} value={name}
              aria-invalid={problem !== null} aria-describedby={problem ? `${id}-problem` : undefined}
              onChange={(event) => setName(event.target.value)} />
          </div>
          {timed && <HoursField hours={hours} change={setHours} label={question.answer_kind === "travel" ? "Hours" : "Hours away, if known"} />}
          {problem && <p id={`${id}-problem`} role="alert">{problem}</p>}
          <div className="actions">
            <button className="action action-main" type="submit">Add this clue</button>
            <button className="action" type="button" onClick={find.skip}>Not known, skip</button>
          </div>
        </form>
      ) : <p>That is the most clues you can type. Remove one to answer this.</p>}
    </section>
  );
}
```

- [ ] **Step 4: Show it on the page**

In `web/src/pages/Find.tsx`, add this line directly above `import { Clues } from "./find/Clues";`:

```tsx
import { AskNext } from "./find/AskNext";
```

In the same file, add this line directly below `            </DotField>`:

```tsx
            {find.question && <AskNext key={find.question.id} find={find} question={find.question} />}
```

- [ ] **Step 5: Add its styles**

Add this at the end of `web/src/pages/find.css`, after one empty line:

```css
/* The question on its amber plate. The red plate gets shorter, so that both stay on the screen. */
.find-side:has(.ask) .dots { height: min(460px, 46svh); min-height: 320px; }
.ask { padding: 22px 24px 24px; background: var(--amber); }
.ask form { display: grid; gap: 16px; justify-items: start; margin-top: 16px; }
.ask h3 { margin: 8px 0 6px; font-size: var(--title); line-height: 1.25; }
.ask .quiet { color: #575046; }
```

- [ ] **Step 6: The gate**

Run: `npm --prefix web test -- src/pages/find/AskNext.test.tsx`
Expected: PASS

- [ ] **Step 7: Commit (the kernel does this; no agent runs git)**

Message: `feat(frontend-ui): ask this next`

### Task 46: Look at every page in a real browser

**Files:**
- Create: `tools/screens.py`
- Create: `docs/design/build/story-start.png`
- Create: `docs/design/build/story-clue-1.png`
- Create: `docs/design/build/story-clue-2.png`
- Create: `docs/design/build/story-clue-3.png`
- Create: `docs/design/build/story-answer.png`
- Create: `docs/design/build/story-end.png`
- Create: `docs/design/build/story-phone.png`
- Create: `docs/design/build/find-start.png`
- Create: `docs/design/build/find-list.png`
- Create: `docs/design/build/find-phone.png`
- Create: `docs/design/build/results.png`
- Create: `docs/design/build/results-phone.png`
- Create: `docs/design/build/about.png`
- Create: `docs/design/build/about-phone.png`

**Depends on:** Task 22, Task 25, Task 28, Task 41, Task 42, Task 44, Task 45
**Effort:** medium
**Requires:** `eval/results/results.json`, `app.py`, `StoryPage() from web/src/pages/Story.tsx, in PAGES at /story`, `ResultsPage() from web/src/pages/Results.tsx, in PAGES at /results`, `FindPage() from web/src/pages/Find.tsx, in PAGES at /`, `AskNext({ find, question }) from web/src/pages/find/AskNext.tsx`

Visual source: docs/design/frontend-reference.md. Build to it exactly; do not restyle.

Builds the pages, starts the real app and opens every page in Chromium: the Story at 1920 × 1080, the others at 1440 px, and all of them at 390 px. It fails if a page has an error, is too wide, asks another website for anything, or does not fit the recording screen. The pictures are kept.

- The app is started without `ADAPTION_API_KEY`, and only typed clues from the invented English example are used. Nothing goes to an AI model.
- The tool does not check or print where any station ranks. Do not add that.
- Playwright is used through `uv run --with`, so it is not added to the project. If Chromium is missing, run `uv run --with playwright==1.66.0 python -m playwright install chromium` once.

From earlier tasks, ready to use:

```text
eval/results/results.json
app.py
StoryPage() from web/src/pages/Story.tsx, in PAGES at /story
ResultsPage() from web/src/pages/Results.tsx, in PAGES at /results
FindPage() from web/src/pages/Find.tsx, in PAGES at /
AskNext({ find, question }) from web/src/pages/find/AskNext.tsx
```

- [ ] **Step 1: Write `tools/screens.py`**

Create `tools/screens.py`:

```python
"""Open every page in a real browser, check it, and save pictures in docs/design/build/.

    uv run --with playwright==1.66.0 python -X utf8 -m tools.screens

Builds the pages and starts its own copy of the app on a free port, without the AI key, so nothing is sent to an AI
model. Add an address, such as http://127.0.0.1:8000, to look at a copy that is already running.
"""

import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
from playwright.sync_api import Browser, Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "design" / "build"
RECORDING, DESKTOP, PHONE = (1920, 1080), (1440, 900), (390, 844)
LOAD_SECONDS = 90


def build() -> None:
    npm = shutil.which("npm")
    if npm is None or subprocess.run([npm, "run", "build"], cwd=ROOT / "web").returncode:
        raise SystemExit("The pages could not be built.")


def start() -> tuple[subprocess.Popen, str]:
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    settings = {name: value for name, value in os.environ.items() if name != "ADAPTION_API_KEY"}
    command = [sys.executable, "-X", "utf8", "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(port),
               "--no-access-log", "--log-level", "warning"]
    return subprocess.Popen(command, cwd=ROOT, env=settings), f"http://127.0.0.1:{port}"


def wait_until_ready(url: str) -> None:
    end = time.monotonic() + LOAD_SECONDS
    while time.monotonic() < end:
        try:
            if httpx.get(f"{url}/api/health", timeout=5).json()["ready"]:
                return
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    raise SystemExit("The server did not become ready.")


class Look:
    """One page in one window size, with everything that went wrong in it."""

    def __init__(self, browser: Browser, url: str, path: str, size: tuple[int, int]):
        self.name, self.problems = f"{path} at {size[0]}", []
        self.page: Page = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
        self.page.on("request", lambda request: self.outside(request.url, url))
        self.page.on("pageerror", lambda error: self.problems.append(f"error: {error}"))
        self.page.on("console", lambda message: message.type == "error" and self.problems.append(message.text))
        self.page.goto(url + path)
        self.page.wait_for_load_state("networkidle")

    def outside(self, address: str, url: str) -> None:
        if not address.startswith((url, "data:", "blob:")):
            self.problems.append(f"asks another website: {address}")

    def save(self, name: str, whole: bool = False) -> None:
        self.page.wait_for_timeout(400)
        if whole:
            self.page.evaluate("window.scrollTo(0, 0)")
        self.page.screenshot(path=OUT / f"{name}.png", full_page=whole)

    def done(self) -> list[str]:
        extra = self.page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        if extra > 0:
            self.problems.append(f"is {extra} px too wide")
        self.page.close()
        return [f"{self.name}: {problem}" for problem in self.problems]


def look_at_story(browser: Browser, url: str) -> list[str]:
    look = Look(browser, url, "/story", RECORDING)
    page = look.page
    next_button = page.get_by_role("button", name="Next")
    page.locator('button[aria-disabled="false"]', has_text="Next").wait_for(timeout=30_000)  # all stations are there
    look.save("story-start")
    for clue in (1, 2, 3):
        page.keyboard.press("ArrowRight")
        page.get_by_text(f"After clue {clue}").wait_for(timeout=20_000)
        look.save(f"story-clue-{clue}")
    page.keyboard.press("ArrowRight")
    look.save("story-answer")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    look.save("story-end")
    box = next_button.bounding_box()
    if next_button.get_attribute("aria-disabled") != "true":
        look.problems.append("the story does not end after three clues, the answer and two closing lines")
    if box is None or box["y"] + box["height"] > RECORDING[1]:
        look.problems.append("the controls do not fit on the recording screen")
    return look.done()


def look_at_find(browser: Browser, url: str, size: tuple[int, int], name: str) -> list[str]:
    """Clues are typed by hand. The names come from the invented English example."""
    look = Look(browser, url, "/", size)
    page = look.page
    page.get_by_role("button", name="English").wait_for()
    if size == DESKTOP:
        look.save("find-start")
    page.get_by_role("button", name="A name").click()
    page.get_by_role("textbox", name="Name, as it was said").first.fill("Rampoor")
    page.get_by_role("button", name="A train ride").click()
    page.get_by_role("textbox", name="City").first.fill("Delhi")
    page.get_by_role("textbox", name="Hours", exact=True).first.fill("10")
    page.locator('.places[aria-busy="false"] .line').first.wait_for(timeout=30_000)
    page.wait_for_timeout(2500)  # the last change is ranked too
    page.locator(".line > summary").first.click()
    look.save(name, whole=True)
    return look.done()


def look_at_text_page(browser: Browser, url: str, path: str, size: tuple[int, int], name: str) -> list[str]:
    look = Look(browser, url, path, size)
    if look.page.get_by_role("alert").count():
        look.problems.append("shows a problem")
    look.save(name, whole=True)
    return look.done()


def look_at_all(url: str) -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        problems = look_at_story(browser, url)
        problems += look_at_text_page(browser, url, "/story", PHONE, "story-phone")
        problems += look_at_find(browser, url, DESKTOP, "find-list")
        problems += look_at_find(browser, url, PHONE, "find-phone")
        for path in ("/results", "/about"):
            problems += look_at_text_page(browser, url, path, DESKTOP, path[1:])
            problems += look_at_text_page(browser, url, path, PHONE, f"{path[1:]}-phone")
        browser.close()
    return problems


def main() -> None:
    if len(sys.argv) > 1:
        problems = look_at_all(sys.argv[1].rstrip("/"))
    else:
        build()
        server, url = start()
        try:
            wait_until_ready(url)
            problems = look_at_all(url)
        finally:
            server.terminate()
            server.wait()
    if problems:
        raise SystemExit("FAIL\n" + "\n".join(problems))
    print(f"PASS: all pages were opened and saved in {OUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run it once**

Run: `uv run --with playwright==1.66.0 python -X utf8 -m tools.screens`
Expected: PASS, and 14 pictures in `docs/design/build/`. It takes about a minute.

If it prints `FAIL`, each line names the page and the problem. If the problem is in a file of an earlier task, do not change that file here: return BLOCKED and quote the lines.

- [ ] **Step 3: Compare the pictures with the reference**

Open every picture in `docs/design/build/` and read `docs/design/frontend-reference.md`. Check that:

- the red plate shows all dots, and no text lies across them;
- names on the plate are inside the plate and can be read;
- text is black or grey on white, in the book serif, and all labels and actions are in typewriter capitals;
- no text is cut off, at 1440 px or at 390 px;
- on the Results page, misses are as easy to see as hits.

If something is wrong, return BLOCKED and say in which picture and where.

- [ ] **Step 4: The gate**

Run: `uv run --with playwright==1.66.0 python -X utf8 -m tools.screens`
Expected: PASS

- [ ] **Step 5: Commit (the kernel does this; no agent runs git)**

Message: `test(frontend-ui): every page checked in a real browser`
