# Phase 3 validation

Local Windows PowerShell with the existing Python 3.12 environment and NumPy 2.2.6. From the repository root after [setup](../../README.md), run the following commands.

~~~powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m scripts.extraction_check
& $p -m scripts.historical_check
& $p -m scripts.benchmark --dev --n 16
& $p -m scripts.benchmark
& $p -m scripts.trend_check
& $p -m scripts.phase3_reports
& $p -m pytest -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
~~~

| Check | Observed |
|---|---|
| Previous and new Python tests | 37 passed. One existing Starlette/AnyIO deprecation warning |
| Vitest | 2 passed, including recommendation controls and absence of the session token in rendered HTML |
| Production build | TypeScript and Vite passed, 29 modules transformed |
| Loopback integration | Vite on 15173 served / and /Recommendations.tsx with 200. Uvicorn on 18080 returned health ok. Vite proxy accepted a session and a $50 cooking request, returned a fictional Midnight Kitchen scale, then one like yielded one event. Servers stopped |
| Simulation | All 41 configurations completed in development and evaluation. Maximum audited violation rate 0 across saved checkpoints |
| Historical screening | Blocked as designed because no separately reviewed eligibility list existed |
| Regression checks | Original Phase 2 report unchanged. See below |

The new tests cover matrix normalization, explicit unknown signals, stock, delivery, price, ownership, category exclusions, infeasibility, all actions, reason weights, repeated negative updates, five selection policies, family suppression, timestamps via structured event construction, stale and spiking trends, aligned and opposed viral examples, deterministic non-timing outputs, cross-session access, stale run IDs and conversation invalidation.

## Extraction results

The [original Phase 2 report](phase2_evaluation_report.md) remains the 182/190-field, 92/100-scenario record. All 190 annotated fields and all 100 scenarios passed after development against those known errors. This is regression coverage.

The new 24 targeted prompts were authored separately from the previous 100. Running the pinned Phase 2 code at d3cc6a8 and current rules on the same file gave 6/29 versus 25/29 annotated fields and 1/24 versus 20/24 exact scenarios. The set intentionally concentrates on earlier weaknesses. It is neither representative nor independently authored. Keep the four unresolved examples visible for review. They concern photgraphy, bouldering, hyphenated science-fiction and a few days. No further tuning used those cases.

## Issues and scope

uv initially could not access its cache. The permitted retry installed the pinned package. The development simulator initially omitted positive polarity and created integer posterior arrays. Explicit polarity and floating-point arrays corrected both failures before the full runs. Vite ran with the previously required sandbox permission. The benchmark JSON is local, with regenerated aggregate figures and intervals retained for review. Runtime measurements vary. Cross-platform execution, browser gesture testing, real recipient outcomes and historical ranking quality were not verified.
