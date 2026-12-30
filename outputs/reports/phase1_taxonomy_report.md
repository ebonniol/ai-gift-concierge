# Phase 1 · Taxonomy and review

The rules in scripts/catalog.py scan normalized source categories and titles with word boundaries. Multiple leaves are allowed. Rule order fixes the primary root for stratification. Known misleading terms such as tablets and generic seeds were narrowed after inspecting an exploratory sample. No training or AI calls.

| Root | Leaves | Eligible | Selected |
|---|---|---:|---:|
| Technology | Projection, Devices | 147 | 147 |
| Kitchen | Baking, Cooking | 480 | 400 |
| Gardening | Planting, Tools | 10 | 10 |
| Games | Tabletop, Play | 978 | 400 |
| Books | Reading, Learning | 24 | 24 |
| Arts | Painting, Crafts | 22 | 22 |
| Travel | Trips, Outdoors | 1,123 | 400 |
| Sentimental | Keepsakes, Novelty | 29 | 29 |
| Beauty | Care, Cosmetics | 3,471 | 400 |
| Fashion | Accessories, Apparel | 1,322 | 400 |
| Home | Decor, Living | 247 | 247 |
| Sports | Fitness, Athletics | 8,938 | 400 |

16,791 of 21,044 in-scope priced listings matched rules (79.8%). All selected rows match by design, 1,046 span multiple roots. Thin gardening and books coverage limits comparisons.

Source title, brand and snapshot are observations. Paths, interest tags, price bands, physical orientation and occasional housewarming suggestions are inferences. Practicality, sentimentality, novelty, entertainment and personalization are tentative positive flags or unknown. No negative labels inferred. Age, quality and verified experience status lack sufficient support. Brand alone gives no quality evidence. The Enricher protocol would propose field values and confidence for review without overwriting facts. Future demographic priors must be weak, explicitly simulated and separately ablated. None applied.

## Review

I inspected the first three hash-ordered titles per predicted root with category checks on ambiguous cases. scripts/audit.py stores the 36 review keys and judgments. Compare data/processed/review.json with historical.json by source_id locally. Labels reflect topical plausibility including broad personal care and art categories, not gifting appropriateness.

32 of 35 labeled rows agreed (91.4%). A pocket magnifier was ambiguous. Sore-throat syrup matched Kitchen through Baking, a playhouse matched Gardening instead of Games, and compression gloves inherited Books from the source. This was a nonblind agent review after rule refinement, with overlapping exploratory examples. It is neither independent human validation nor a population accuracy estimate. No recall estimate for unmatched rows.

For human review, hide predicted interests, paths and rule flags. Review titles and descriptions, mark an acceptable primary root or Other, separately flag unsafe or unsuitable products and resolve uncertain cases before comparison. Expand with unseen and unmatched listings before drawing quality conclusions.
