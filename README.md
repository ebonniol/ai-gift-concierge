# AI Gift Concierge

A mobile-first gift decision aid by Eloy Bonniol. This independent redevelopment follows a [two-day Walmart case competition team prototype](https://github.com/ebonniol/Walmart-Case-Competition). The original work belongs to that team. This project uses a fresh architecture and a fictional retail concept. It has no official Walmart affiliation.

**Phase 0 complete.** Only a development placeholder and health API run today. See [specification](PROJECT_SPEC.md), [status](PROGRESS.md) and [handoff](outputs/reports/phase0_handoff.md).

## Reproduce locally

From the repository root use Node 26.15.1, npm 11.21.3 and uv 0.12.13 with CPython 3.12.14. Initial installation needs package registry access and possibly a Python download. No environment file, key, database or remote runtime service is required. Use a clean checkout for environment creation.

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

Expected results are two pytest passes, one Vitest pass, a production build, two 200 responses and `{"status":"ok"}`. The smoke check starts and stops both processes. For interactive use, run the following in separate terminals and stop each with Ctrl+C.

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
