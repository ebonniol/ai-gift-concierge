import { createRoot } from "react-dom/client";
import { App } from "./App";
import { Storefront } from "./Storefront";
import "@fontsource-variable/dm-sans/index.css";
import "./shop.css";

createRoot(document.getElementById("root")!).render(
  location.pathname === "/analysis" ? (
    <>
      <div className="lab">
        <a href="/">Back to Ribbon</a>
        <h1>Analytical demo</h1>
        <details>
          <summary>Evaluation and policy guide</summary>
          <p>
            64 fictional recipients, visits 2-6. Confidence weighting improved
            initial utility from 0.275 to 0.487 and reduced mean swipes from
            11.33 to 8.65. Synthetic outcomes only.
          </p>
          <p>
            Greedy favors current scores. Diagonal UCB adds an exploration
            bonus. Change ranking or policy between runs to compare.
          </p>
        </details>
      </div>
      <App />
    </>
  ) : (
    <Storefront />
  ),
);
