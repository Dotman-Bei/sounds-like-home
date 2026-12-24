/** Every page, in the order of the bar. The router and the bar both use this list. */

import { AboutPage } from "./pages/About";
import type { PageEntry } from "./ui/Frame";

export const PAGES: readonly PageEntry[] = [
  { path: "/about", title: "About", Page: AboutPage },
];
