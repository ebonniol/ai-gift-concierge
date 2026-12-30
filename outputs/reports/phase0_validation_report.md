# Phase 0 validation — Windows PowerShell

Detected Node 26.15.1 and npm 11.21.3. The python command was missing and py -0p found no registered interpreter. uv 0.12.13 found 3.11, 3.12 and 3.14 installations. Selected CPython 3.12.14.

## Initial dependency resolution

```powershell
uv --version
uv python list --only-installed
uv venv --python 3.12
uv pip compile backend/requirements.in -o backend/requirements.txt
uv pip sync backend/requirements.txt
npm.cmd --prefix frontend install --no-audit --no-fund --fetch-retries=1
```

Sandbox cache access failed. The permitted retry resolved and installed 21 Python packages and added 49 npm packages. npm flagged the esbuild postinstall script for review. No global allowlist was changed.

## Executed checks

```powershell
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

| Check | Observed result |
|---|---|
| pytest | 2 passed. Starlette TestClient emitted an AnyIO BlockingPortal deprecation warning |
| Vitest | 1 passed in test mode |
| TypeScript and Vite | Passed, 27 modules transformed |
| Vite development server | HTTP 200 for root HTML and main.tsx |
| Uvicorn | GET /health HTTP 200 with `{"status":"ok"}` |

Initial startup on 5173 and 8000 failed. Diagnostic retry on 15173 and 18080 exposed denied parent directory access during esbuild dependency optimization. Repeating the server block outside the sandbox succeeded. Both processes were stopped. No key or external service was used at runtime. No commit was made.

For clean reproduction use [README](../../README.md) with npm ci and the pinned requirements instead of regenerating locks. Linux instructions are untested. No interactive browser, end-to-end shopping or production readiness checks were included. No outstanding local validation blocker.
