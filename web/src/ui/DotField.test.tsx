import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { STATIONS } from "../data/testing";
import { DotField } from "./DotField";
import { EvidenceList, Trouble } from "./parts";

afterEach(cleanup);

test("the picture has a text for screen readers, and pins are named", () => {
  render(<DotField stations={STATIONS} label="3 stations as dots." pins={[{ key: "a", lat: 25, lon: 81, text: "Birpat", kind: "ring" }]} />);
  expect(screen.getByRole("img", { name: "3 stations as dots." })).toBeTruthy();
  expect(screen.getByText("Birpat")).toBeTruthy();
});

test("the plate is there before the stations are", () => {
  render(<DotField stations={null} label="Loading"><p>Note</p></DotField>);
  expect(screen.getByText("Note")).toBeTruthy();
});

test("evidence says in words whether a clue speaks for or against a place", () => {
  render(<EvidenceList evidence={[
    { clue_id: "a", support: "for", fit: 1, text: "One." }, { clue_id: "b", support: "against", fit: 0, text: "Two." },
    { clue_id: "c", support: "weak", fit: 0.4, text: "Three." }, { clue_id: "d", support: "unknown", fit: 0.1, text: "Four." }]} />);
  expect(screen.getAllByRole("listitem").map((item) => item.textContent)).toEqual(["● ForOne.", "○ AgainstTwo.", "◐ WeakThree.", "– UnknownFour."]);
});

test("a problem is announced", () => {
  render(<Trouble message="Not available." />);
  expect(screen.getByRole("alert").textContent).toBe("Not available.");
});
