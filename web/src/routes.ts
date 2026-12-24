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
