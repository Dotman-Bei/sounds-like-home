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
  const nameLabel = clue.kind === "travel" ? "City" : "Name, as it was said";
  const fixed = clue.kind === "guess" || clue.kind === "other"; // nothing to type: a guess is the AI's, a detail is only its quote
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
        {fixed ? clue.names.length > 0 && <ul>{clue.names.map((name) => <li key={name}>{name}</li>)}</ul> : (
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
            {clue.kind !== "travel" && names.length < MAX_VERSIONS && (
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
