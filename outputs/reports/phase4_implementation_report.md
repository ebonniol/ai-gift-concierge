# Phase 4 implementation

Phase 4 extends the synthetic development console. It does not expose historical listings, activate external services, make purchases or write permanent gift history.

| Local component | Change |
|---|---|
| backend/shortlist.py | Discovery extends the existing engine with configurable initialization, stopping diagnostics, separate final pool, three selectors, explanations and decision history |
| backend/api.py and backend/recommend_api.py | Locked session access, revision validation, status and choice routes |
| frontend/Recommendations.tsx and frontend/Shortlist.tsx | Swipe counter, evidence, stop criteria, method comparison, early review, continuation and temporary selection |
| scripts/phase4_sim.py | Paired trajectories, checkpoints, cold comparisons, stress tests and offline metrics |
| scripts/phase4_reports.py | Reproducible benchmark, sensitivity results, eight SVGs and aggregate portfolio metrics |
| scripts/phase4_latency.py | Loopback proxy timing and integration checks |
| tests/test_shortlist.py and frontend/App.test.tsx | Decision, constraint, revision, repeatability and rendering tests |

## API

Create a session, submit a fictional request, and use X-Session as in Phase 3. All paths below are relative to /api/recommendations. The token scopes state. An opaque run_id distinguishes experiments, and revision increments after each swipe or decision. Use the most recent values in requests. The shared lock prevents simultaneous write races. Neither the browser nor the API receives simulated ground truth.

| Route | Input or result |
|---|---|
| POST /init | Example `{"learner":"fixed","policy":"ucb","controls":{"stop":"hybrid","minimum":5,"maximum":15}}`. Starts a fresh run and returns the pending card |
| GET /status | Current suggestion, reason, revision, evidence, stability, coverage, boundary gap, uncertainty and perturbation robustness |
| GET /state | Full snapshot including swipe history, decision log, temporary selection and shortlist |
| POST /swipe | Current run_id, revision, product_id, action and optional reason. Repeated or paused writes return 409 |
| POST /finish | Current run_id and revision. Optional options object, e.g. `{"method":"joint","diversity":0.1,"pool":18}`. Manual at any time |
| POST /shortlist | Same body. Accepts the current automatic suggestion and records the policy reason. Rejects early acceptance with 409 |
| POST /continue | Current run_id and revision. Clears list and choice, resumes the same pending card, retains evidence, rejects exhaustion |
| POST /select | Current run_id, revision and a listed product_id. Checks feasibility again. Temporary choice only |
| POST /reset | Current run_id and revision. Discards recommendation state. POST /api/reset clears the whole conversation |

The shopper can ignore a stop suggestion and keep swiping. To compare methods on the same state, change the dropdown and request the list again. Every regeneration invalidates the older list and clears its selection. A new conversation message invalidates the entire experiment, including passes and likes, and requires initialization against the updated request. Decision logs survive within the run. Store lifetime is one local process.

For compatibility, legacy swipes without revision remain accepted before the first decision only for the correct pending ID. Legacy empty recommendation resets are accepted before decisions. Phase 3 init defaults remain Beta and epsilon when omitted. The console explicitly chooses fixed updates and diagonal contextual UCB. Omitted finish options use MMR. Explicitly specify method when passing a custom options object.

## Evaluation boundaries

No new library or model dependency. Previous reports and benchmark files are unchanged. Only synthetic products were used. A simulated manual-finish proxy and actual API decisions are distinct. No observed shopper sample was available. Results quantify the simulation and cannot establish satisfaction. No independent usability study or live mobile test was run.

See [stopping](phase4_stopping_methodology.md), [optimization](phase4_optimization_methodology.md), [benchmark](phase4_benchmark_report.md), [sensitivity](phase4_sensitivity_report.md), [validation](phase4_validation_report.md) and [handoff](phase4_handoff.md).
