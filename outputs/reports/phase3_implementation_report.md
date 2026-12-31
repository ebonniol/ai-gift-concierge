# Phase 3 implementation

The local development console supports repeatable recommendation experiments. It uses the existing 240 fictional listings. No live model, demographic prior, external trend source, checkout, convergence decision or optimized shortlist was introduced.

## Components

| Location | Responsibility |
|---|---|
| backend/conversation.py | English extraction improvements and existing validated shopping state |
| backend/recommend.py | Catalog feature matrix, eligibility, confirmed profile interface, cold rankers, three learners, exploration, validated events |
| backend/api.py, backend/main.py, backend/recommend_api.py | Single-worker session store, run lifecycle and router |
| frontend/App.tsx, frontend/Recommendations.tsx | Inspectable cards, feedback, reasons, weights and score components |
| scripts/benchmark.py, scripts/phase3_reports.py | Paired experiments, uncertainty, diagrams and aggregate reports |
| scripts/extraction_check.py, scripts/historical_check.py, scripts/trend_check.py | Archived baseline comparison, private allowlist gate and synthetic signal checks |
| tests/test_recommend.py, tests/phase3_fresh.txt, frontend/App.test.tsx | Regression, isolation, numerical and rendering checks |

Added NumPy 2.2.6 to both backend dependency files for vector arithmetic. The vocabulary is derived in sorted order per catalog. No locally provisioned pretrained sentence model with verified rights was identified. To avoid large downloads, semantic matching uses a curated concept vocabulary and lexical TF-IDF. This cannot measure general embedding quality.

## Local API

Create a session and send the request as in [Phase 2](phase2_implementation_report.md). Use its X-Session header on every route below. Paths are relative to /api/recommendations.

| Verb and path | Contract |
|---|---|
| POST /init | Empty JSON object for defaults, or Settings fields including ranking, encoding, learner, policy, seed, rate, prior, epsilon, optimism and trend. Replaces the current run |
| GET /next | Current pending card. Repeated reads do not consume another exposure |
| POST /swipe | JSON with run_id, product_id, action (pass, like, super_like) and optional pass reason. Returns updated state and the next preview |
| GET /state | Run identifier, configuration, evidence, weights, event history, pending card and ranking |
| GET /ranked | Up to 20 unseen candidates ordered by exploitation score, with component values |
| POST /reset | Invalidate the recommendation run. Keep the conversation |

Example initialization body is `{"learner":"fixed","policy":"ucb","ranking":"hybrid","seed":41,"trend":0.06}`. Pass reason codes are price, owned, style, category, occasion, similar and other. Cards and trend scenarios are synthetic. The console defaults to Beta with epsilon-greedy for exploratory comparison.

A random run identifier scopes the public event session_id without logging the bearer token. The lock serializes selection and updates. Wrong run, repeated product or out-of-order swipe returns 409. Invalid inputs return 422 and unknown sessions 404. Changing conversation state or resetting invalidates the run. Replay needs the same normalized request, profile, catalog order, version, settings, seed and ordered actions. History is memory-only and disappears on reset or process exit.

## Data boundaries and taxonomy

The synthetic API never loads historical titles. No private/eligible_history.json approval list existed. The separate local screening command stopped before loading historical products. It accepts a private JSON array with a namespaced id, approved true, reviewer and reviewed_on for each individually reviewed listing. It still blocks flagged items. It can report aggregate feasibility and cold scores using historical prices only. No historical preference-quality benchmark was run because there is no approved subset or linked feedback. The private taxonomy worksheet is not suitability approval.

Keep the original single-root result of 20/35 definite AI-assisted labels unchanged. For a future multi-label study, freeze the label definitions, matching rules, primary-root endpoint and sample design first. Draw fresh stratified items including unmatched and rare roots, with inverse sampling weights for population estimates. Hide predictions. Two independent raters should choose all supported roots, a primary root and a separate safety label, or abstain. Record disagreement before adjudication. Report exact-set agreement, per-item Jaccard, micro and macro F1, per-root support, abstention rates and bootstrap intervals by product family. Retain a separate test split after any tuning. The current single-root synthetic fixture cannot test gains from overlapping labels.
