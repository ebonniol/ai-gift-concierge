# Applied Analytics Notebook integration

Target [portfolio](https://github.com/ebonniol/ebonniol.github.io) route `/projects/walmart-gift-assistant/` is provisional. Leave that repository unchanged. State the historical team contribution and independent redevelopment clearly.

Plan an independent public HTTPS app with responsive desktop and mobile layouts, guest access and a visible new-tab link. If embedding is practical, restrict frame ancestors to approved portfolio origins and test focus, sizing and storage restrictions. Keep the link available if embedding fails.

Provide a resettable seeded demo with fictional products, a local fallback when AI services fail and no visitor credentials. Keep provider keys on the server. Exclude private profiles from demos and screenshots.

Future deliverables include mobile and desktop screenshots, architecture and feedback diagrams, a reproducible evaluation summary with limitations, a walkthrough and verified demo links.

## Local Phase 2 artifacts

See the [conversation diagram](diagrams/phase2_conversation.svg) and [synthetic extraction evaluation](evaluation/phase2_evaluation_report.md). These are local project artifacts only. No public app or portfolio site was changed.

## Phase 3 local artifacts

Use [aggregate synthetic intervals](evaluation/phase3_metrics.md), [utility](diagrams/phase3_utility.svg), [regret](diagrams/phase3_cumulative.svg), [sensitivity](diagrams/phase3_sensitivity.svg) and [trend comparisons](diagrams/phase3_trend.svg) with the [simulation assumptions](../outputs/reports/phase3_simulation_report.md). Editable diagrams cover [features](diagrams/phase3_features.svg), [updates](diagrams/phase3_learning.svg), [Bayesian credit](diagrams/phase3_bayes.svg) and [exploration](diagrams/phase3_exploration.svg). Regenerate with python -m scripts.phase3_reports after the full benchmark. No retailer content or personal labels are included.

## Phase 4 local artifacts

The [simulated metrics](evaluation/phase4_metrics.md) accompany the [stopping flow](diagrams/phase4_stopping.svg), [optimization model](diagrams/phase4_optimization.svg), [quality curve](diagrams/phase4_quality.svg), [effort comparison](diagrams/phase4_fixed.svg), [stopping distribution](diagrams/phase4_distribution.svg), [diversity trade-off](diagrams/phase4_diversity.svg), [frontier](diagrams/phase4_frontier.svg) and [fictional example](diagrams/phase4_examples.svg). Recreate with python -m scripts.phase4_reports after the Phase 4 simulation. See the [assumptions](../outputs/reports/phase4_stopping_methodology.md).

## Phase 5 local artifacts

[Repeated-visit metrics](evaluation/phase5_metrics.md) and fictional diagrams cover [structure](diagrams/phase5_structure.svg), [workflow](diagrams/phase5_workflow.svg), [evidence](diagrams/phase5_evidence.svg), [evolution](diagrams/phase5_evolution.svg), [quality](diagrams/phase5_quality.svg), [memory](diagrams/phase5_memory.svg), [drift](diagrams/phase5_drift.svg), [occasions](diagrams/phase5_occasions.svg). Recreate with the [handoff](../outputs/reports/phase5_handoff.md).

## Phase 6

[Shopper experience, screenshots, journey and demonstration](phase6.md). Recommended Notebook image: [desktop shortlist](screenshots/phase6_final.png).

## Phase 7 integration

[Collaboration, notes and simulated checkout](phase7.md) extends the Phase 6 shortlist story with a price-free reviewer view and a retry-safe planned gift. All assets remain local.
