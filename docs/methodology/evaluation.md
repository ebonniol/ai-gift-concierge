# Evaluation plan

| Evidence | Measures | Interpretation |
|---|---|---|
| Historical events with valid held-out relevance | Precision@K, Recall@K, NDCG@K against popularity and keyword baselines | Split by time before feature creation. Define positives, candidate set and K first. Report coverage and cold-start slices. Purchases proxy demand only |
| Annotated synthetic prompts, later consented examples | Per-field exact match, entity F1, clarification and contradiction handling | Include ambiguous recipients, changing budgets, missing dates and conflicting constraints. Score abstention separately |
| Synthetic catalogs and seeded preference simulations | Fraction of displayed items over budget or violating any hard rule, feasible shortlist rate, mean pairwise item distance, utility gain per swipe, median swipes to stop and cumulative regret versus best feasible action | Compare fixed and adaptive policies on identical seeds, including noisy feedback and fewer than three feasible items. Vary simulator assumptions. Report uncertainty across runs |
| Local traces, later approved services | Median and p95 end-to-end latency, requests and billed cost per completed session | Separate fallback, cold start and paid runs. Report failures and retries |
| Consenting shoppers, separately recipients | Shortlist usefulness, completion, interactions, subsequent regret and direct satisfaction | Distinguish shopper confidence from recipient outcomes. Check exposure by category and price band |

Predefine stopping thresholds on validation runs. Test confidence calibration and diversity against relevance on untouched cases. No performance claims yet.

## Phase 2 local measurement

Use tests/development.txt for development and tests/heldout.txt for separate evaluation. Each line contains a story with turns separated by >> and a pipe followed by expected final fields. See the [measured report](../../outputs/reports/phase2_evaluation_report.md). Preserve this version and create a fresh blind split before using observed failures for optimization.

## Phase 3

The [simulation protocol](../../outputs/reports/phase3_simulation_report.md) defines metrics and common seed comparisons. Use scripts.benchmark --dev --n 16 for development. Treat evaluated seeds 8000 through 8095 and tests/phase3_fresh.txt as inspected for future work. Keep the archived Phase 2 benchmark separate from re-evaluated regression results.

## Phase 4

Use the [paired stopping protocol](../../outputs/reports/phase4_stopping_methodology.md) with separate development and evaluation trajectories. Seeds 12000 through 12015 and 16000 through 16127 have been inspected. Use fresh seeds for any future confirmatory comparisons. Never treat repeated checkpoints and selector variants as independent replications.

## Phase 5 longitudinal evaluation

Separate 8 development and 64 evaluation seeds. Pair policies by recipient, retain within-world dependence and write feedback only after scoring each visit. Report initial and final utility, effort, ownership and budget checks alongside sensitivity to stale facts. See [design](phase5_design.md) and [estimates](../../outputs/reports/phase5_longitudinal_evaluation.md).
