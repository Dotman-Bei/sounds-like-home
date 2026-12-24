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
