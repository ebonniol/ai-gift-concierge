# Decision log

| Status | Choice | Rationale and alternatives |
|---|---|---|
| Approved scope | Independent fictional retailer, local work through Phase 4 | Preserve team credit and leave historical and portfolio repositories untouched |
| Provisional implementation | Vite React TypeScript and FastAPI Pydantic, independently tested | Exercises intended stack without coupling the placeholder to API availability. Defer PWA and storage |
| Local tooling | uv with Python 3.12.14, Node 26.15.1 and npm 11.21.3 | Available runtimes with successful checks. Lock transitive packages for repeatability. Reassess supported production versions before deployment |
| Phase 0 proposal | Synthetic products plus separate UCI transaction study | Documented reuse path. Walmart samples need rights checks. Amazon is larger and less directly aligned |
| Open | Fulfillment assumptions, consent and retention | Define evaluation scope before collecting data. Compare guest-only sessions with opt-in persistence |
| Open | Ranking baselines, relevance labels, stopping rule and diversity target | Decide after profiling. Compare fixed interaction counts with confidence-based stopping |
| Deferred | Hosting, iframe policy, AI provider and costs | Review independent guest demo and fallback before connecting any live service |

## Approved Phase 1 direction

Prioritize historical Walmart US products in USD, aiming for 1,000-5,000 usable records across broad categories. Enrich only with authorized retail data. Add explicitly synthetic products only where needed for gaps or a rights-safe public demonstration. Display real data and images only with confirmed rights. Simulate inventory and fulfillment.

Combine source attributes and interpretable taxonomy rules with optional reviewed AI enrichment later. Explore historical, seasonal and emerging social trends separately. Any demographic priors must remain weak, simulated and subordinate to recipient evidence. Study UCI and Amazon separately from the catalog and each other.

Local implementation uses a deterministic 400-listing cap per primary group to limit sports dominance. Exclude Health, Baby and Household Essentials roots from this first slice. Review these choices before using it as a benchmark. No external trend ingestion approved by this implementation.

## Phase 2 implementation choices

- Local English rules by default. Optional validated provider path for first-turn extraction only. Follow-ups use deterministic state updates. No paid API.
- In-memory single-process store and random per-console session token. Switching clears the active context. Durable profiles, retention controls, authentication and timezone selection remain open.
- Keep taxonomy independent of gift suitability. Preserve all historical listings and gate them pending review. Use 240 synthetic listings for development.
- Use one adaptive question per turn. Benchmark against a fixed prompt count. Keep human evaluation separate from synthetic results.

## Approved Phase 3 scope

Use categorical and semantic product representations and weighted hybrid initial ranking after hard feasibility checks. Separate shopping constraints, confirmed profile information and session preference vectors. Support pass, like and super-like with optional pass reasons. Compare fixed updates, Bayesian preferences and online logistic regression independently from random, greedy, epsilon-greedy, contextual UCB and posterior sampling policies.

Bound trend influence through configurable caps. Use reproducible simulations, benchmarking, sensitivity tests and component removals. Keep fictional experiments separate from local historical Walmart evaluation, which requires approved listings and permitted use. No swipe-derived fact becomes permanent automatically.

Implementation choices remain provisional. TF-IDF with taxonomy expansion keeps the demo offline. A fractional independent Beta model shares evidence across active attributes. An in-memory locked run per conversation prevents repeated updates. Keep fixed UCB, fixed greedy and Beta epsilon as comparison arms pending independent validation. No selection of a production policy, terminal rule or final shortlist.

## Phase 4 experimental choices

- Use fixed updates and diagonal contextual UCB as a reference. Retain the other four comparison arms. Stop suggestions never force a shopper to finish.
- Preserve hard constraints separately from confidence. Use a configurable decay option for uncertain initial cues. Keep a distinct final pool including previously liked items.
- Provisional console defaults are hybrid stopping and MMR with diversity weight 0.10. The common experimental reference uses exact bounded triple enumeration. No third-party solver is needed for 816 triples.
- Selection is session-only. Replacing or resuming a list clears the selection. New conversation messages invalidate the recommendation run. No production threshold or measured interaction cost has been approved.

## Phase 5 | 2027-01-01

Use an owner-scoped SQLite repository, 30-day opaque guest cookie and two-hour idle shopping capability. Store structured observations on request. Confirm in place and never promote a pass to a category dislike. Use provisional confidence weighting at 0.18, with configurable decay and a 180-day reference half-life. Give current explicit roots priority. Filter exact given items independently. Observe leap birthdays on February's last day. Use in-app previews and opt-in calendar alarms. See [evidence](outputs/reports/phase5_longitudinal_evaluation.md).

## Phase 6 | 2027-01-02

Use Ribbon at / and preserve the technical console at /analysis. Route gestures through existing revision-checked mutations. Keep undo unavailable until a full reversal is supported. Use tab storage for the opaque shopping capability and a separate opt-in guest cookie. Bundle original representative studio illustrations with a limited fictional data projection. Verify the browser journey against a temporary database.

## Phase 7 | 2027-01-02

Use a separate consultation HTML entry and a strict snapshot allowlist. Keep invitation secrets in fragments and request headers, with digests in SQLite. Require distinct owner credentials for management. Treat anonymous voting as advisory. Keep messages short and generic. Use deterministic local templates because the provider mock does not generate notes. Save ideas separately from selection. Reuse gift rows for idempotent simulated plans. Confirming never means given. See [architecture](outputs/reports/phase7_checkout_and_data_architecture.md).
