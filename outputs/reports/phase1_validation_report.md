# Phase 1 validation · Windows PowerShell

Run from repository root after [environment setup](../../README.md). Actual successful module and test commands follow.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m scripts.acquire
& $p -m scripts.uci
& $p -m scripts.catalog
& $p -m scripts.trends
& $p -m scripts.trends --input data/processed/synthetic_trends.json
& $p -m scripts.audit
& $p -m pytest -q
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
```

| Check | Result |
|---|---|
| Acquisition | Public Kaggle metadata and ZIP succeeded after sandbox network denial. Acquisition script accepted the same snapshot on retry. GitHub metadata API returned 403. UCI stream worked after correcting outer ZIP handling |
| Python | 15 passed including existing health and fixture tests. One existing Starlette/AnyIO deprecation warning |
| Coverage | Header rejection, price/currency, normalization, provenance, synthetic isolation, ID stability, deduplication, rules, matching, JSON input validation, mixed sources, missingness, staleness and scenarios |
| Frontend | Vitest 1 passed. TypeScript and Vite production build passed, 27 modules transformed |
| Local servers | Started Vite and Uvicorn using the [Phase 0 PowerShell procedure](phase0_validation_report.md) with loopback ports 15173 and 18080. Root, main.tsx and health returned 200. Stopped both |
| Trend and review artifacts | 68 observations validated. 36 review keys resolved. Both aggregate SVGs parsed with ElementTree |

## Repeatability

After generation, executed the following checks. Nine hashes matched on the final rerun. First comparison during development included newly created audit artifacts, so both sides were regenerated before comparing the final version.

```powershell
$before=(Get-FileHash data/processed/*.json,data/fixtures/demo.json,outputs/figures/*.svg).Hash
& $p -m scripts.catalog
& $p -m scripts.trends
& $p -m scripts.trends --input data/processed/synthetic_trends.json
& $p -m scripts.audit
$after=(Get-FileHash data/processed/*.json,data/fixtures/demo.json,outputs/figures/*.svg).Hash
Compare-Object $before $after
```

Linux, live provider integrations, independent human accuracy and public display clearance remain unverified. The bounded UCI reader depends on the observed workbook layout. Never treat the aggregate trace as a representative evaluation.
