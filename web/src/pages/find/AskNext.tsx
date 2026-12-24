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
