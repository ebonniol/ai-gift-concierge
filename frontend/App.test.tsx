import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { Recommendations } from "./Recommendations";
import { App } from "./App";

test("reports the frontend environment", () => {
  expect(renderToStaticMarkup(<App />)).toContain("Frontend ready (test)");
});

test("recommendation controls expose learning and policy settings", () => {
  const html = renderToStaticMarkup(<Recommendations token="private-token" disabled={false}/>);
  expect(html).toContain("Start recommendations");
  expect(html).toContain("thompson");
  expect(html).toContain("logistic");
  expect(html).not.toContain("private-token");
});
