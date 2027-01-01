# Phase 4 validation

Validated locally on Windows with the existing Python and Node environment. No added dependency or API credential. The Phase 3 simulator, JSON benchmark path and published-in-repository results were left separate.

## Commands and results

~~~powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m scripts.phase4_sim --dev
& $p -m scripts.phase4_sim
& $p -m scripts.phase4_reports
& $p -m pytest -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
~~~

| Check | Result |
|---|---|
| Python | 51 passed, including previous tests. Existing Starlette/AnyIO deprecation warning |
| Frontend | 3 Vitest tests passed including manual review and continuation controls. TypeScript and Vite built 30 modules |
| Stability and evidence | Minimum, advisory maximum, rank and weight changes, confidence gate, repeated price passes and single super-like checks passed |
| Eligibility and decisions | Ownership, price variants, retained likes, changing budget, exhaustion, short lists, deterministic selection and family uniqueness passed |
| Session lifecycle | Tested separate sessions, early and accepted finish, duplicate and stale mutations, selection, resume, reset and obsolete list invalidation |
| Simulation | Replay check passed excluding wall time. Static arm verified constant exploitation scores. No invalid items among 28,800 returned slots in the 75 primary comparisons |

## Local HTTP measurement

Start Uvicorn and Vite as in [README](../../README.md). Run `.\.venv\Scripts\python.exe -m scripts.phase4_latency` in another terminal. The development proxy and UI module returned HTTP 200 and health returned ok. A temporary fictional $50 cooking request received a like, three feasible alternatives per response, a selection, continuation and reset.

| Method | Median ms | p95 ms |
|---|---:|---:|
| Top three | 10.62 | 11.48 |
| MMR | 11.06 | 23.35 |
| Joint | 9.19 | 11.94 |

Thirty timed POST /finish requests per method after one warm-up each on the same one-swipe run. Durations include loopback, Vite proxy, API processing, revalidation, snapshot serialization and JSON decoding. Fixed execution order and OS scheduling make latency comparisons noisy. Optimizer-only means are reported separately. Both servers were stopped. These checks did not exercise physical mobile devices or collect user behavior.

## Corrections and remaining limits

The initial development export failed because a NumPy integer was not JSON serializable. Converting the violation count to a Python integer fixed it. The development cue schedule was balanced across the four conditions before evaluation. An initial static comparison inherited decay. It was corrected to freeze base scores and the complete held-out run was regenerated without changing decision thresholds. The final run also includes pre-swipe diagnostics. Running the development command again uses the current 0.10 coefficient. To reproduce the original 0.22 development comparison, evaluate the d22 sensitivity row and the joint reference on those development seeds.

Vite checks used the existing permission workflow for the known esbuild sandbox restriction. No live services, Linux execution, historical ranking, independent human evaluation or real checkout were tested.
