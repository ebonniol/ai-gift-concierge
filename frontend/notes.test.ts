import { test, expect } from "vitest";
import { suggest, limits, openings, type Tone } from "./notes";
test("local occasion, tone, variation and length contracts", () => {
  let cases = 0;
  const started = performance.now();
  for (const event of [
    "Birthday",
    "Anniversary",
    "Graduation",
    "Christmas",
    "New home",
  ])
    for (const tone of Object.keys(openings) as Tone[])
      for (const length of Object.keys(limits) as (keyof typeof limits)[]) {
        const text = (v: number) =>
          suggest(tone, length, v, event, "mother", "Enjoy the garden!");
        const first = text(0);
        expect(first.toLowerCase()).toContain(event.toLowerCase());
        expect(first).toContain(openings[tone][0]);
        expect(first).toBe(text(0));
        expect(first).not.toBe(text(1));
        expect(first.length).toBeLessThanOrEqual(limits[length]);
        expect(first).not.toMatch(/remember when|last year|always loved/i);
        cases++;
      }
  expect(cases).toBe(75);
  expect(performance.now()).toBeGreaterThanOrEqual(started);
});
test("empty details stay optional", () =>
  expect(suggest("Short and simple", "Short", 0, "", "", "")).toBe("For you."));
