# Phase 5 personalization methodology

## Evidence lifecycle

The shopper decides when to capture structured topics. Conversation preferences carry their extraction confidence. Like and super-like evidence carries 0.35 and 0.70 respectively, selections 0.70. One topic per capture session is retained. Conversation takes precedence over the same literal selection topic, which takes precedence over a swipe. Passes, budgets, deadlines, temporary exclusions and unselected recommendations add no category dislike. Captured suggestions have strength 0.8. Pending evidence from the active session is excluded from its own reinitialization. A new visit may use suggestions before confirmation unless confirmed-only mode is selected.

Review edits the same observation, marks the fact confirmed with confidence one, and supersedes previous active rows for that literal topic. Rejection or withdrawal removes ranking influence. Deletion removes the row. Different literal topics may map to one taxonomy root. Opposing confirmed values on a root average, while confirmed evidence overrides pending evidence there. A current explicit topic or requested/excluded root removes the corresponding historical adjustment. Unmapped topics remain editable but may have no matching item.

## Aggregation

For each root, sum signed strength times weight and divide by the greater of one and the sum of weights. This retains weak evidence at low mass and bounds saturated signals. Future timestamps, rejected and superseded evidence contribute zero. Confirmed facts remain stable until corrected. Equal mode gives pending rows unit weight. Weighted mode multiplies confidence by reliability (conversation 0.55, swipe 0.45, selection 0.75). Decay mode also multiplies by 2^(−elapsed days / half-life), default 180 days. Occasion-tagged behavioral evidence matches only the same occasion and decays four times faster. Untagged behavior is general. Confirmed mode ignores pending rows. None disables historical taste, while runtime still respects known ownership.

For hybrid and content ranking, average the resulting signals across each item's interest tags, multiply by the configured weight (0–0.45), add to both initial score and anchor, clip to [0,1] and refresh. Historical signals never restore excluded candidates. Popularity and random comparisons keep their original scores. The console exposes root contributions and source details separately. The ordinary Phase 4 conversation initialization control is independent.

## Decision

Use weighted memory at 0.18 for new guests, keep confirmed-only for conservative review and allow decay as an experiment. On development seeds weighted had the highest initial utility among the five primary policies. On held-out returns it improved initial utility by 0.167 over ownership alone (approximate 95% interval 0.136–0.197). Equal weighting had a slightly higher final mean (0.728 vs 0.723). Decay at 180 days discounted much of the evidence between 160-day visits. A 720-day half-life was competitive. The weight and half-life are provisional.

Anchoring matters. Under an abrupt change the weighted initial mean fell from 0.596 to 0.258 and reached 0.495 by visit six. In that subgroup, replacing an outdated confirmation after visit four raised mean initial utility on visits five and six from 0.368 to 0.722 under decay. Across groups the final correction effect was uncertain. Encourage review when tastes change. Never convert age into a negative fact. See [paired tables and design](phase5_longitudinal_evaluation.md).
