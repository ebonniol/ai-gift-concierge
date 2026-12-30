# Decision log

| Status | Choice | Rationale and alternatives |
|---|---|---|
| Approved scope | Independent fictional retailer, local work through Phase 2 | Preserve team credit and leave historical and portfolio repositories untouched |
| Provisional implementation | Vite React TypeScript and FastAPI Pydantic, independently tested | Exercises intended stack without coupling the placeholder to API availability. Defer PWA and storage |
| Local tooling | uv with Python 3.12.14, Node 26.15.1 and npm 11.21.3 | Available runtimes with successful checks. Lock transitive packages for repeatability. Reassess supported production versions before deployment |
| Phase 0 proposal | Synthetic products plus separate UCI transaction study | Documented reuse path. Walmart samples need rights checks. Amazon is larger and less directly aligned |
| Open | Fulfillment assumptions, consent and retention | Define evaluation scope before collecting data. Compare guest-only sessions with opt-in persistence |
| Open | Ranking baselines, relevance labels, stopping rule and diversity target | Decide after profiling. Compare fixed interaction counts with confidence-based stopping |
| Deferred | Hosting, iframe policy, AI provider and costs | Review independent guest demo and fallback before connecting any live service |

## Approved Phase 1 direction

Prioritize historical Walmart US products in USD, aiming for 1,000?5,000 usable records across broad categories. Enrich only with authorized retail data. Add explicitly synthetic products only where needed for gaps or a rights-safe public demonstration. Display real data and images only with confirmed rights. Simulate inventory and fulfillment.

Combine source attributes and interpretable taxonomy rules with optional reviewed AI enrichment later. Explore historical, seasonal and emerging social trends separately. Any demographic priors must remain weak, simulated and subordinate to recipient evidence. Study UCI and Amazon separately from the catalog and each other.

Local implementation uses a deterministic 400-listing cap per primary group to limit sports dominance. Exclude Health, Baby and Household Essentials roots from this first slice. Review these choices before using it as a benchmark. No external trend ingestion approved by this implementation.

## Phase 2 implementation choices

- Local English rules by default. Optional validated provider path for first-turn extraction only. Follow-ups use deterministic state updates. No paid API.
- In-memory single-process store and random per-console session token. Switching clears the active context. Durable profiles, retention controls, authentication and timezone selection remain open.
- Keep taxonomy independent of gift suitability. Preserve all historical listings and gate them pending review. Use 240 synthetic listings for development.
- Use one adaptive question per turn. Benchmark against a fixed prompt count. Keep human evaluation separate from synthetic results.
