import { Shortlist } from "./Shortlist";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { Recommendations } from "./Recommendations";
import { App } from "./App";

test("reports the frontend environment", () => {
  const html=renderToStaticMarkup(<App />);
  expect(html).toContain("Frontend ready (test)");
  expect(html).toContain("Enable recipient memory");
  expect(html).not.toContain("Delete all guest data");
});

test("recommendation controls expose learning and policy settings", () => {
  const html = renderToStaticMarkup(<Recommendations token="private-token" disabled={false}/>);
  expect(html).toContain("Start recommendations");
  expect(html).toContain("thompson");
  expect(html).toContain("logistic");
  expect(html).not.toContain("private-token");
});

test("shortlist keeps explicit finish and continue controls visible", () => {
  const run = {
    revision: 1, remaining: 2, selected:null,
    status: {recommended:true,reason:"stable_recommendations",distance:0,cosine:1,overlap:1,
      jaccard:1,uncertainty:0.2,evidence:3,positive:2,robustness:1},
    shortlist:{method:"mmr",reason:"manual_request",items:[],limitation:"No options"}
  };
  const html = renderToStaticMarkup(<Shortlist run={run} method="mmr" change={()=>{}} submit={()=>{}}/>);
  expect(html).toContain("Show my recommendations");
  expect(html).toContain("Continue exploring");
  expect(html).toContain("No options");
});
