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
  const time = hours === null ? "" : `, about ${hours} hour${hours === 1 ? "" : "s"}`;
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
