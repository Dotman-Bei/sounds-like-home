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
