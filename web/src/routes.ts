/** Every page, in the order of the bar. The router and the bar both use this list. */

import { AboutPage } from "./pages/About";
import { FindPage } from "./pages/Find";
import { ResultsPage } from "./pages/Results";
import { StoryPage } from "./pages/Story";
import type { PageEntry } from "./ui/Frame";

export const PAGES: readonly PageEntry[] = [
  { path: "/", title: "Find", Page: FindPage },
  { path: "/story", title: "Story", wide: true, Page: StoryPage },
  { path: "/results", title: "Results", Page: ResultsPage },
  { path: "/about", title: "About", Page: AboutPage },
];
