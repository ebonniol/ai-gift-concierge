# Phase 2 validation

Windows PowerShell, existing local environment. Run from repository root.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.closeout
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.evaluate
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
~~~

| Check | Observed |
|---|---|
| Review and eligibility | 36 joined, 35 definite, 240 eligible synthetic products |
| Python | 22 passed, including all 15 previous tests. Existing Starlette/AnyIO deprecation warning |
| Vitest | 1 passed. Existing static rendering check |
| TypeScript and Vite | Production build passed, 28 modules transformed |
| Local servers | UI root and App.tsx HTTP 200. Backend health ok. Session creation and proxied message returned expected 5000-cent maximum |
| Evaluation | 20 development and 100 held-out scenarios, 182/190 held-out annotated fields correct |

The sandbox denied esbuild parent-directory access while loading the new Vite configuration. The authorized retry outside the sandbox passed. Server processes were stopped after verification. Python tests exercised schema rejection, age ranges, dates, budgets, polarity, ownership, correction, same-relationship switches, reset, isolation, invalid tokens, malformed provider output and eligibility. No live model comparison. No interactive device or audio recording tests. Linux remains unverified.

For manual reproduction launch both terminals as documented in [README](../../README.md), then run the following in a third terminal.

~~~powershell
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:15173/).StatusCode
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:15173/App.tsx).StatusCode
(Invoke-RestMethod http://127.0.0.1:18080/health).status
$t = Invoke-RestMethod http://127.0.0.1:15173/api/sessions -Method Post
(Invoke-RestMethod http://127.0.0.1:15173/api/messages -Method Post -Headers @{'X-Session'=$t.token} -Body '{"text":"My mom loves cooking, under $50"}' -ContentType application/json).request.constraints.maximum
~~~

The evaluation was rerun after additional isolation and provenance safeguards. Aggregate field counts were unchanged. Timings vary per run. Treat the cases as regression data after this review.
