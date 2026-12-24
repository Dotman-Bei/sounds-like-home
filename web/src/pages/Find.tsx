/** The Find page: notes, then clues, then a shortlist of places to call. */

import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router";
import { getHealth, getStations } from "../data/api";
import type { Shortlist } from "../data/types";
import { useFind } from "../data/useFind";
import { useResource } from "../data/useResource";
import { DotField, type Pin } from "../ui/DotField";
import { HouseMark, Section, Trouble } from "../ui/parts";
import { AskNext } from "./find/AskNext";
import { Clues } from "./find/Clues";
import { Notes } from "./find/Notes";
import { Places } from "./find/Places";
import "./find.css";

const CHECK_AGAIN_MS = 3000;

/** The server's state. While it is still loading its data, it is asked again every few seconds. */
function useHealth() {
  const { data, error, retry } = useResource(getHealth);
  const [health, setHealth] = useState(data);
  useEffect(() => {
    if (data === null) return;
    setHealth(data);
    if (data.ready) return;
    const timer = setTimeout(retry, CHECK_AGAIN_MS);
    return () => clearTimeout(timer);
  }, [data, retry]);
  return { health, error, retry };
}

/** The lead place of each line, numbered. The first is last in the list, so that it is drawn on top. */
export function pinsOf(shortlist: Shortlist | null): Pin[] {
  const pins: Pin[] = [];
  shortlist?.lines.forEach(({ place }, index) => {
    if (place.lat === null || place.lon === null) return;
    pins.push({ key: String(place.id), lat: place.lat, lon: place.lon, text: String(index + 1), kind: "number" });
  });
  return pins.reverse();
}

export function FindPage() {
  const find = useFind();
  const stations = useResource(getStations);
  const { health, error, retry } = useHealth();
  const { shortlist, ranking } = find;
  const pins = useMemo(() => pinsOf(shortlist), [shortlist]);

  return (
    <div className="page find">
      <div className="intro">
        <HouseMark />
        <h1>Turn the few things a lost person remembers into places to call.</h1>
        <p className="actions">
          <Link className="action" to="/story">See the story</Link>
          <Link className="action" to="/results">See the results</Link>
        </p>
        {error && <Trouble message={error} retry={retry} />}
        {health && !health.ready && <p className="quiet" role="status">The server is still loading its place data. You can start; the first list may take a little longer.</p>}
      </div>
      <Section title="Notes" id="notes-title"><Notes find={find} health={health} /></Section>
      <Section title="Clues" id="clues-title"><Clues find={find} /></Section>
      <Section title="Places to call" id="places-title">
        <div className="halves">
          <div className="find-side">
            <DotField stations={stations.data} pins={pins}
              label={`Railway stations in India as dots, with ${pins.length} numbered place${pins.length === 1 ? "" : "s"} from the list.`}>
              {stations.error && <div className="empty"><Trouble message={stations.error} retry={stations.retry} /></div>}
              <p className="note label"><span>Dots are railway stations</span><span>Numbers are lines in the list</span></p>
            </DotField>
            {find.question && <AskNext key={find.question.id} find={find} question={find.question} />}
          </div>
          <div>
            <div aria-live="polite">
              {ranking && <p className="quiet">Ranking the places.{shortlist && " The list below is from before your last change."}</p>}
              {shortlist?.too_little && <p className="plate thin">{shortlist.too_little}</p>}
            </div>
            {find.rankError && <Trouble message={find.rankError} retry={find.retryRank} />}
            {shortlist && <Places shortlist={shortlist} old={ranking} />}
            {!shortlist && !ranking && !find.rankError && <p className="quiet">The list appears here as soon as there is one clue.</p>}
          </div>
        </div>
      </Section>
    </div>
  );
}
