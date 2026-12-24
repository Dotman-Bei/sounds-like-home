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
