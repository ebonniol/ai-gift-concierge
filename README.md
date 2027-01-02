# AI Gift Concierge

A mobile-first gift decision aid by Eloy Bonniol. This independent redevelopment follows a [two-day Walmart case competition team prototype](https://github.com/ebonniol/Walmart-Case-Competition). The original work belongs to that team. This project uses a fresh architecture and a fictional retail concept. It has no official Walmart affiliation.

**Phase 7 implemented locally.** Open Ribbon to find a gift. Save fictional recipients and return for another occasion. Explore synthetic gifts, inspect stopping suggestions and compare three shortlist methods. See [specification](PROJECT_SPEC.md), [status](PROGRESS.md) and [handoff](outputs/reports/phase7_handoff.md).

## Reproduce locally

From the repository root use Node 26.15.1, npm 11.21.3 and uv 0.12.13 with CPython 3.12.14. Initial installation needs package registry access and possibly a Python download. No environment file, key, preconfigured database or remote runtime service is required. Use a clean checkout for environment creation.

### Windows PowerShell

```powershell
uv venv --python 3.12.14
uv pip sync backend/requirements.txt
npm.cmd --prefix frontend ci --no-audit --no-fund
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
$api = Start-Process .\.venv\Scripts\python.exe -ArgumentList '-m uvicorn backend.main:app --host 127.0.0.1 --port 18080' -RedirectStandardError api.log -PassThru -WindowStyle Hidden
$ui = Start-Process node -ArgumentList 'node_modules/vite/bin/vite.js --host 127.0.0.1 --port 15173 --strictPort' -WorkingDirectory (Resolve-Path frontend) -RedirectStandardError ui.log -PassThru -WindowStyle Hidden
try {
  Start-Sleep -Seconds 5
  if ($api.HasExited -or $ui.HasExited) { Get-Content api.log,ui.log; throw 'Server startup failed' }
  (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:15173/).StatusCode
  (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:15173/main.tsx).StatusCode
  (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:18080/health).Content
} finally {
  foreach ($server in @($api,$ui)) { if (!$server.HasExited) { Stop-Process -InputObject $server } }
}
```

Expected results are 51 pytest passes, three Vitest passes, a production build, two 200 responses and `{"status":"ok"}`. The smoke check starts and stops both processes. For interactive use, run the following in separate terminals and stop each with Ctrl+C.

```powershell
npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --port 15173 --strictPort
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 18080
```

### Linux equivalents

```sh
uv venv --python 3.12.14
uv pip sync backend/requirements.txt
npm --prefix frontend ci --no-audit --no-fund
.venv/bin/python -m pytest -q
npm --prefix frontend test
npm --prefix frontend run build
# Run the next two commands in separate terminals
npm --prefix frontend run dev -- --host 127.0.0.1 --port 15173 --strictPort
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 18080
# From another shell
curl -fsS http://127.0.0.1:15173/
curl -fsS http://127.0.0.1:18080/health
```

## Repository map

| Path | Purpose |
|---|---|
| frontend, backend, tests | Client and Vitest check, API and dependencies, Python tests |
| data | Ignored raw, interim and processed records plus a synthetic fixture |
| scripts, docs | Future automation, architecture, methodology and data contracts |
| outputs | Phase reports and future tables and figures |
| portfolio | Integration plan, screenshots, diagrams and evaluation materials |

Read AGENTS.md before working. Keep local personal records under private/ and review all files before staging.

## Phase 1 reproduction

Use the environment above from the repository root. The first and last commands access external public datasets. Skip acquisition if the raw CSV already exists. Linux users can substitute .venv/bin/python for the Python executable.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m scripts.acquire
& $p -m scripts.catalog
& $p -m scripts.trends
& $p -m scripts.trends --input data/processed/synthetic_trends.json
& $p -m scripts.audit
& $p -m scripts.uci
```

If automated access fails, open the [PromptCloud dataset](https://www.kaggle.com/datasets/promptcloud/walmart-product-data-2019), confirm CC0 and use Download with an authorized session if needed. Extract home/sdf/marketing_sample_for_walmart_com-ecommerce__20191201_20191231__30k_data.csv from the ZIP. Save as data/raw/promptcloud.csv. Verify with Get-FileHash data/raw/promptcloud.csv against the [audit](outputs/reports/phase1_data_audit.md). Stop on changed license or snapshot. Skip scripts.acquire and resume with scripts.catalog.

Keep historical.json, audit.json, review.json, blind_review.json, synthetic_trends.json and comparison.json under ignored data/processed. The audit expects the documented snapshot. Copy the blind worksheet before entering labels because regeneration replaces it. Only data/fixtures/demo.json is the 240-product fictional demo. See [trend contract](outputs/reports/phase1_trend_feasibility.md) before validating any permitted JSON. No social account or API key is needed.

## Conversation console

From the repository root run these in separate PowerShell terminals after environment setup.

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 18080
npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --port 15173 --strictPort
~~~

Open http://127.0.0.1:15173/analysis and try "My dad loves cycling and coffee", "Around $60", then "Avoid cycling equipment". Inspect the constraints and expand the result. Reset clears server state for the current token. Use fictional data. Stop both servers with Ctrl+C. The Vite development proxy forwards /api to port 18080. A static production build would need a separate same-origin proxy.

Optional dictation may use external browser speech services. Review the consent message before starting. Transcripts are editable and only sent to the app on submission.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.closeout
.\.venv\Scripts\python.exe -m scripts.extraction_check
~~~

The first command regenerates the fictional demo and local eligibility sidecar, and compares the private worksheet when available. Run after scripts.catalog for historical flags. The second compares the pinned Phase 2 Git revision with the current rules. It needs local Git history and leaves archived reports intact. See [API and closeout](outputs/reports/phase2_implementation_report.md), [method](outputs/reports/phase2_extraction_methodology.md) and [evaluation](outputs/reports/phase2_evaluation_report.md).

## Recommendation lab

Use the two terminals in the conversation section. Send a fictional request, then choose a learner, policy and optional trend cap. Click Start recommendations, inspect the preview, and try Pass, Like or Super-like. Optional pass reasons affect learning. Reset recommendations to compare settings on the same request. Sending a chat message clears the experiment. The synthetic fixture works without historical downloads, an account or a key.

The following commands regenerate Phase 3 outputs. Skip them for Phase 4. Run from the repository root in PowerShell. If upgrading a Phase 2 checkout, sync the pinned environment first. On Linux use .venv/bin/python instead of the Windows interpreter.

~~~powershell
uv pip sync backend/requirements.txt
$p = '.\.venv\Scripts\python.exe'
& $p -m scripts.benchmark --dev --n 16
& $p -m scripts.benchmark
& $p -m scripts.phase3_reports
& $p -m scripts.trend_check
& $p -m scripts.historical_check
~~~

The benchmark writes local JSON under outputs/tables. The report command regenerates aggregate reports, diagrams and portfolio metrics, including machine-specific timings. Historical screening stops without an approved private allowlist. See [routes](outputs/reports/phase3_implementation_report.md), [methods](outputs/reports/phase3_recommendation_methodology.md), [simulation](outputs/reports/phase3_simulation_report.md), [benchmark](outputs/reports/phase3_benchmark_report.md), [sensitivity](outputs/reports/phase3_sensitivity_report.md) and [validation](outputs/reports/phase3_validation_report.md).

## Phase 4 shortlist lab

Start the two local servers using the conversation section. Send a fictional request such as "My mom loves cooking and gardening, under $80". Choose Start recommendations. Use Show my recommendations whenever you want, even before swiping. Accept suggested stop records a policy-driven review. Compare Top three, MMR and Joint optimization by choosing a method and regenerating the list.

Selection stays in this session until explicitly saved. Continue exploring clears the list and selection while keeping feedback. A new chat message discards the whole recommendation run. Reset session clears the conversation. These are alternatives, not a bundle. Restrictive requests can yield fewer than three options.

~~~powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m scripts.phase4_sim --dev
& $p -m scripts.phase4_sim
& $p -m scripts.phase4_reports
# Optional, while both local servers are running
& $p -m scripts.phase4_latency
~~~

Use .venv/bin/python on Linux. Evaluation writes local outputs/tables/phase4.json. The report command regenerates Phase 4 aggregate metrics and diagrams, including machine-specific timings. No prior benchmark regeneration, additional packages, sign-in, dataset download or API key is needed in the prepared environment.

Read the [API](outputs/reports/phase4_implementation_report.md), [stopping rules](outputs/reports/phase4_stopping_methodology.md), [optimization model](outputs/reports/phase4_optimization_methodology.md), [benchmark](outputs/reports/phase4_benchmark_report.md), [sensitivity analysis](outputs/reports/phase4_sensitivity_report.md), [validation](outputs/reports/phase4_validation_report.md) and [handoff](outputs/reports/phase7_handoff.md).

## Phase 5 returning recipients

Sync backend/requirements.txt for timezone data. The API initializes private/guests.sqlite3 automatically. Override the file with GIFT_DB before starting the server. Use one local worker and the same host throughout. Only use fictional details.

Enable recipient memory, create a profile and choose Start gifting. Review explicitly saved suggestions and edit gift status separately. Enable reminders in settings for upcoming events. Reset session preserves saved profiles. Delete all guest data before clearing browser cookies. Keep downloaded exports private.

Follow the [returning shopper demo and restart check](outputs/reports/phase5_handoff.md). The simulation commands in that handoff recreate the [evaluation](outputs/reports/phase5_longitudinal_evaluation.md) and eight diagram pairs. Review [privacy limits](outputs/reports/phase5_privacy_and_validation_report.md) before testing.

## Phase 6 | Ribbon

Run npm ci in frontend after upgrading. Start the same API and Vite servers above. Visit http://127.0.0.1:15173/ for the shopper experience and /analysis for the earlier technical console. No API key is needed. Use fictional data only. See the [user guide](outputs/reports/phase6_user_guide.md), [portfolio gallery](portfolio/phase6.md) and [test and screenshot commands](outputs/reports/phase6_handoff.md).

## Phase 7 | Get an opinion and plan a gift

Use the normal local servers above. Review picks and choose Help me decide to create a price-free invitation. Paste the copied link in another private browser window on the same computer. Treat the link as private. Revoke it after testing. No text is sent automatically. Select any gift and choose Simulated checkout to try a manual message or a local template. Confirmation records a plan for a saved profile or a temporary result without memory.

See the [manual walkthrough and test commands](outputs/reports/phase7_handoff.md), [privacy limits](outputs/reports/phase7_privacy_and_validation_report.md) and [portfolio integration summary](portfolio/phase7.md). The API upgrades local SQLite files to schema 3 automatically. Keep backups private.
