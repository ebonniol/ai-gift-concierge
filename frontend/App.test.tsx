import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { App } from "./App";

test("reports the frontend environment", () => {
  expect(renderToStaticMarkup(<App />)).toContain("Frontend ready (test)");
});
