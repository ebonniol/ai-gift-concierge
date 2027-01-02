# Phase 6 handoff

Implemented locally and stopped for review. No checkout, collaboration, notes, messaging, hosting, push or external portfolio edits. The [portfolio gallery](../../portfolio/phase6.md) contains seven screenshots, the comparison and a journey diagram.

## Reproduction

From the root, activate the existing Python environment and sync backend/requirements.txt if necessary. Use npm.cmd on Windows. Install the pinned frontend dependencies and matching browser if absent.

```sh
npm --prefix frontend ci
npm --prefix frontend exec -- playwright install chromium
python -m pytest -q
npm --prefix frontend test
npm --prefix frontend run build
python -m scripts.phase6_browser
```

The last command needs ports 15173 and 18080 free. It replaces only the Phase 6 screenshots and uses disposable data. To rebuild the fixture display projection run python -m scripts.phase6_catalog. The PNGs ship with this project. No AI key or image regeneration is required.

Read the [implementation](phase6_implementation_report.md), [design](phase6_ux_design_report.md), [validation and limits](phase6_validation_report.md) and [manual demo](phase6_user_guide.md). Before a public demonstration, check physical devices, browser-specific voice and cookie behavior, assistive technology and image transfer size.

## Recommended Phase 7 discussion

Consider explicit, revocable price-free opinion requests, consent and expiry for voting, editable personal notes, and a clearly labeled simulated checkout with idempotent gift-history transitions. Decide on permissions and privacy before implementation. These features remain out of scope here.
