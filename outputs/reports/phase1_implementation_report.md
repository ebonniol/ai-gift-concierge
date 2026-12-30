# Phase 1 · Implementation

| Files | Purpose |
|---|---|
| scripts/acquire.py, scripts/catalog.py | Public license check, archive import, normalized USD snapshots, source IDs, duplicate filtering, tentative variant tokens and field provenance |
| scripts/trends.py, scripts/uci.py | Typed provider interface, JSON validation, synthetic experiments, keyword baseline and separate bounded retail comparison |
| scripts/audit.py, tests/test_phase1.py | Review labels, blind worksheet generation, aggregate diagrams and regression tests |
| data/fixtures/demo.json | Twelve fictional listings, independent of historical records |
| outputs/figures and portfolio/diagrams | phase1_catalog.svg and phase1_trends.svg in both directories |
| Root documentation | Updated AGENTS.md, README.md, PROJECT_SPEC.md, PROGRESS.md, DECISIONS.md and LIMITATIONS.md. Narrow .gitignore exceptions for synthetic demo and public-safe aggregate diagrams |
| outputs/reports | Six Phase 1 Markdown reports covering implementation, data, taxonomy, trends, validation and handoff |

The existing Python environment sufficed. Raw CSV and generated JSON outputs stay local. The US sample met the target without supplemental licensed retail data. Synthetic listings serve the separate public demo. Inventory and delivery use constant simulation placeholders. No UI changes, model, service activation or deployment.

Open items include independent human review, confirmation of display rights, safety exclusions and validation of provider permissions. No full Amazon import or live social collection. The source lacks trusted variant families. No relationships inferred from title similarity.
