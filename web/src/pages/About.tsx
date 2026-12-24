/** The About page: limits, safety rules, privacy and credits. Fixed text only. */

import { CONTACT_RULE, Group, HouseMark } from "../ui/parts";
import "./about.css";

const LIMITS = [
  "It searches India only, and only places that are in our data.",
  "It ranks places by how well they fit the clues. It cannot tell whether a clue is true.",
  "Many official villages have no exact position in our data. They are placed at the centre of their sub-district and marked.",
  "Train times come from a public timetable file. They are a guide and not a record of any one journey.",
  "The Hindi and Bengali example notes were written by an AI model and nobody has checked them.",
];

const RULES = [
  "No clue can remove a place. A wrong clue costs a place some weight and never all of it.",
  "It says nothing about nationality or citizenship. A spoken language is kept as a note and never scored.",
  "It does not ask for a name, a photo or a school.",
  "It stops at places to call. " + CONTACT_RULE,
  "It draws no borders. The dots are railway stations.",
];

const PRIVACY = [
  "If you press “Read the notes”, the notes go to an outside AI model run by Adaption. Please leave out people’s names.",
  "If you type clues by hand, nothing goes to an AI model.",
  "We do not store or log notes or clues. There are no accounts and no cookies, and nothing is saved in your browser.",
];

const DATA: { name: string; use: string; licence: string; url: string }[] = [
  { name: "© OpenStreetMap contributors", use: "Villages, towns and neighbourhoods", licence: "ODbL", url: "https://www.openstreetmap.org/copyright" },
  { name: "GeoNames", use: "Places, rivers, hills and other spellings", licence: "CC BY 4.0", url: "https://www.geonames.org/" },
  { name: "Local Government Directory", use: "Official villages", licence: "GODL-India", url: "https://lgdirectory.gov.in/" },
  { name: "DataMeet railways", use: "Stations and trains", licence: "CC0", url: "https://github.com/datameet/railways" },
];

const Rows = ({ rows }: { rows: string[] }) => <ul className="ruled">{rows.map((row) => <li key={row}>{row}</li>)}</ul>;

export function AboutPage() {
  return (
    <div className="page">
      <div className="intro">
        <HouseMark />
        <h1>Sounds Like Home turns the few things a lost person remembers into a ranked list of places in India to call, with the reasons for each.</h1>
      </div>
      <div className="section halves">
        <div className="plate about-plate"><HouseMark /></div>
        <div>
          <Group label="Who it is for">
            <p>A caseworker or anti-trafficking officer with a page of interview notes, looking for the next place to call.</p>
          </Group>
          <Group label="Safety rules"><Rows rows={RULES} /></Group>
          <Group label="Limits"><Rows rows={LIMITS} /></Group>
          <Group label="Privacy"><Rows rows={PRIVACY} /></Group>
          <Group label="Data">
            <ul className="ruled">
              {DATA.map((source) => (
                <li key={source.name}>
                  <span><a href={source.url} rel="noreferrer">{source.name}</a><br /><span className="quiet">{source.use}</span></span>
                  <span className="label quiet">{source.licence}</span>
                </li>
              ))}
            </ul>
          </Group>
          <Group label="Saroo Brierley">
            <p>The Story page follows the true story that Saroo Brierley tells in his book A Long Way Home. He and his publishers have no connection with this project and have not endorsed it.</p>
          </Group>
        </div>
      </div>
    </div>
  );
}
