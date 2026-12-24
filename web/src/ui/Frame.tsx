/** What surrounds every page: the bar, the page itself and the foot. */

import { useEffect, useRef, type ReactNode } from "react";
import { Link, NavLink, useLocation } from "react-router";

export interface PageEntry {
  path: string;
  title: string;
  /** The page uses the whole width of the window, and so does the bar above it. */
  wide?: boolean;
  Page: () => ReactNode;
}

export function Frame({ pages, children }: { pages: readonly PageEntry[]; children: ReactNode }) {
  const { pathname } = useLocation();
  const page = pages.find((entry) => entry.path === pathname);
  const main = useRef<HTMLElement>(null);
  const shown = useRef(pathname);

  useEffect(() => {
    document.title = page ? `${page.title} · Sounds Like Home` : "Sounds Like Home";
    if (shown.current === pathname) return; // the first page keeps the browser's own focus
    shown.current = pathname;
    window.scrollTo(0, 0);
    main.current?.focus({ preventScroll: true });
  }, [page, pathname]);

  return (
    <>
      <a className="skip label" href="#main">Skip to the page</a>
      <header className="bar">
        <div className={page?.wide ? "bar-in bar-wide" : "bar-in"}>
          <Link className="label" to="/">Sounds Like Home</Link>
          <nav aria-label="Pages">
            {pages.map((entry) => <NavLink className="label" key={entry.path} to={entry.path} end>{entry.title}</NavLink>)}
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
