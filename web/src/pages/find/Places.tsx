/** The shortlist: up to ten lines, each of which opens to show its evidence. */

import type { FoldedPlace, Line, Shortlist } from "../../data/types";
import { placeText, positionText, shareText } from "../../data/words";
import { CONTACT_RULE, EvidenceList, NOT_AN_ANSWER } from "../../ui/parts";

function Folded({ item }: { item: FoldedPlace }) {
  const rough = positionText(item.place);
  return (
    <details>
      <summary>{placeText(item.place)}{rough && <span className="small quiet"> {rough}</span>}</summary>
      <EvidenceList evidence={item.evidence} />
    </details>
  );
}

function PlaceLine({ line, number }: { line: Line; number: number }) {
  const { place, folded, folded_count: all } = line;
  const rough = positionText(place);
  const region = [place.sub_district, place.district, place.state].filter(Boolean).join(", ");
  return (
    <li>
      <details className="line">
        <summary>
          <span className="label">{number}</span>
          <span>
            {place.name}
            <br /><span className="quiet">{region || "District not known"}</span>
            {rough && <><br /><span className="small quiet">{rough}</span></>}
          </span>
          <span className="label quiet">{shareText(line.share)}</span>
        </summary>
        <div className="line-body">
          <EvidenceList evidence={line.evidence} />
          {folded.length > 0 && (
            <div className="folded">
              <p className="label quiet">Close by, with a similar name</p>
              {folded.map((item) => <Folded item={item} key={item.place.id} />)}
              {all > folded.length && <p className="small quiet">And {all - folded.length} more.</p>}
            </div>
          )}
        </div>
      </details>
    </li>
  );
}

export function Places({ shortlist, old }: { shortlist: Shortlist; old: boolean }) {
  return (
    <div className={old ? "places places-old" : "places"} aria-busy={old}>
      <p className="label quiet">{shortlist.searched.toLocaleString("en-GB")} places searched. Share of the weight on the right</p>
      <ol>{shortlist.lines.map((line, index) => <PlaceLine line={line} number={index + 1} key={line.place.id} />)}</ol>
      <p>{NOT_AN_ANSWER}</p>
      <p>{CONTACT_RULE}</p>
    </div>
  );
}
