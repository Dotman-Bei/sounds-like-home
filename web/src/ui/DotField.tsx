/** All railway stations as dots on a red plate. The dots draw the country by themselves: no map, no borders. */

import { useEffect, useMemo, useRef, useState, type CSSProperties, type ReactNode } from "react";
import type { Stations } from "../data/types";
import { type Box, type Mark, fitTo, looksOf, shareMarks, shiftInside, tagPlace } from "./dots";
import "./dots.css";

export interface Pin {
  key: string;
  lat: number;
  lon: number;
  text: string;
  /** "ring" circles a dot and names it. "number" is a small numbered disc. Discs that would hide each other share one. */
  kind: "ring" | "number";
  /** Which side the name goes on, when there is room. */
  side?: "left" | "right";
}

const FADE_MS = 700;
const stillness = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;

export function DotField({ stations, weights, pins = [], label, children }: {
  stations: Stations | null;
  weights?: number[] | undefined;
  pins?: Pin[];
  /** What a screen reader says in place of the picture. */
  label: string;
  children?: ReactNode;
}) {
  const field = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const drawn = useRef<ReturnType<typeof looksOf> | null>(null);
  const [box, setBox] = useState<Box>({ width: 840, height: 840 });

  useEffect(() => {
    const element = field.current;
    if (!element || typeof ResizeObserver === "undefined") return;
    const watcher = new ResizeObserver(() => {
      if (element.clientWidth > 0) setBox({ width: element.clientWidth, height: element.clientHeight });
    });
    watcher.observe(element);
    return () => watcher.disconnect();
  }, []);

  const fit = useMemo(() => (stations ? fitTo(stations, box) : null), [stations, box]);
  const target = useMemo(() => (stations ? looksOf(stations.names.length, weights) : null), [stations, weights]);

  useEffect(() => {
    const pen = canvas.current?.getContext?.("2d");
    if (!canvas.current || !pen || !stations || !fit || !target) return;
    const sharp = window.devicePixelRatio || 1;
    canvas.current.width = Math.round(box.width * sharp);
    canvas.current.height = Math.round(box.height * sharp);
    const unit = Math.min(box.width, box.height) / 1000;
    const points = stations.lat.map((lat, index) => fit(lat, stations.lon[index] ?? 0));
    const order = points.map((_, index) => index).sort((a, b) => (target.radius[a] ?? 0) - (target.radius[b] ?? 0));
    const from = drawn.current ?? { radius: target.radius, alpha: new Float32Array(points.length) };
    const blend = (a = 0, b = 0, part = 1) => a + (b - a) * part;

    const draw = (part: number) => {
      const now = { radius: new Float32Array(points.length), alpha: new Float32Array(points.length) };
      pen.setTransform(sharp, 0, 0, sharp, 0, 0);
      pen.clearRect(0, 0, box.width, box.height);
      pen.fillStyle = "#ffffff";
      for (const index of order) {
        const [x, y] = points[index] ?? [0, 0];
        const radius = blend(from.radius[index], target.radius[index], part);
        const alpha = blend(from.alpha[index], target.alpha[index], part);
        now.radius[index] = radius;
        now.alpha[index] = alpha;
        pen.globalAlpha = alpha;
        pen.beginPath();
        pen.arc(x, y, Math.max(0.6, radius * unit), 0, 2 * Math.PI);
        pen.fill();
      }
      drawn.current = now;
    };

    if (stillness()) return draw(1);
    let frame = 0;
    const start = performance.now();
    const step = (time: number) => {
      const part = Math.min(1, Math.max(0, time - start) / FADE_MS);
      draw(1 - (1 - part) ** 3);
      if (part < 1) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    return () => cancelAnimationFrame(frame);
  }, [stations, fit, target, box]);

  const marks = useMemo(() => {
    if (!fit) return [];
    return shareMarks(pins.filter((pin) => pin.kind === "number").map(({ key, lat, lon, text }): Mark => {
      const [x, y] = fit(lat, lon);
      return { key, x, y, text };
    }));
  }, [fit, pins]);

  return (
    <div className="plate dots">
      <div className="field" ref={field}>
        <canvas ref={canvas} role="img" aria-label={label} />
        {fit && pins.filter((pin) => pin.kind === "ring").map((pin) => {
          const [x, y] = fit(pin.lat, pin.lon);
          const { side, shift } = tagPlace(x, pin.text, box.width, pin.side ?? "right");
          return (
            <span className={`pin pin-ring pin-${side}`} key={pin.key} aria-hidden="true"
              style={{ left: x, top: y, "--shift": `${shift}px` } as CSSProperties}>
              <span className="label">{pin.text}</span>
            </span>
          );
        })}
        {marks.map((mark) => (
          <span className="pin pin-number" key={mark.key} aria-hidden="true"
            style={{ left: mark.x, top: mark.y, "--shift": `${shiftInside(mark, box.width)}px` } as CSSProperties}>
            <span className="label">{mark.text}</span>
          </span>
        ))}
      </div>
      {children}
    </div>
  );
}
