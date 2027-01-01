# Adaptive stopping methodology

![Advisory stopping process](../figures/phase4_stopping.svg)

## Initialization

Let B be the Phase 3 base score and A the same score recomputed without conversational preference candidates. A retains confirmed profile information, occasion, explicit requests and all feasibility rules. Let c be the mean reported conversational confidence and g the configurable initial influence (default 1). Neither is estimated from hidden outcomes. The new base is A + f(B - A).

| Variant | f |
|---|---|
| Existing | 1. Phase 3 already uses per-topic confidence in its preference component |
| Confidence | gc |
| Confirmed | 0.45gc when confirmed likes or dislikes exist, gc otherwise |
| Decay | gc / (1 + (1 - gc) E), where E is accumulated absolute reward |

No cue means B and A coincide. All methods preserve the original feature context during subsequent weight updates. The adjustment operates on the initial score, not hard exclusions. This can attenuate even an accurate but incomplete cue. In the static arm initial scores stay fixed. Swipes still govern which items can return and which receive recorded feedback bonuses.

## Observable diagnostics

At initialization and after each swipe, compute these quantities on the eligible final pool before diversity optimization. The ranking is the exploitation order, not the exploratory next card.

- Top-three overlap is shared IDs divided by three. Top-five Jaccard is intersection over union. Movement averages absolute rank changes across that union using zero-based positions and five for a missing item.
- Preference change is the Euclidean norm of the update. Cosine compares consecutive weights, returning zero for undefined direction. E = sum of absolute signed rewards. Price, owned, duplicate and occasion passes add no preference evidence.
- Boundary gap is score three minus score four or zero when unavailable. Coverage is the fraction of candidate positive interest roots exposed with a nonzero reward. No stated interests gives neutral coverage of one.
- For Beta features use v = 4ab / ((a+b)^2(a+b+1)). For other learners use v = 1/(1 + accumulated squared feature exposure). The reported uncertainty is the top-three mean of sqrt(sum x_j^2 v_j). Independence is approximate. The fixed-weight estimate is a heuristic.
- Robustness averages top-three overlap against four deterministic Gaussian feature perturbations with SD 0.04 and a separate random stream. Scores and diagnostics are not probabilities. A stable ranking can still be wrong.

## Provisional rule

Suggest a limited list immediately if fewer than three families remain. Otherwise flag exhaustion when no cards remain, then enforce the advisory cap. Fixed budgets of 5, 10, 15 or 25 use no early evidence rule. Other rules require at least five interactions, two positive actions, E at least 2 and enough comparisons for the window. One super-like is insufficient.

Ranking stability requires overlap at least 2/3, Jaccard at least 0.60 and movement at most 2 for each of two successive comparisons. Preference stability requires change at most 0.32 and cosine at least 0.92 in each. Confidence requires uncertainty at most 0.40, robustness at least 2/3, gap at least 0.005 and interest coverage at least half. Separate comparison rules use each test on its own after the common safeguards. Hybrid requires ranking stability and either preference stability or confidence. Default cap is 15. All stopping suggestions are advisory. A manual finish always remains available.

The Controls schema exposes stop, minimum, maximum, window, evidence, positives, change, uncertainty, initialization and influence. Remaining diagnostic cutoffs are experimental code constants. No thresholds were fitted on evaluation seeds.

## Simulation and metrics

[Phase 3 utility mechanisms](phase3_simulation_report.md) and eight groups are retained. Fixed updates use diagonal contextual UCB, greedy or epsilon-greedy. Fractional Beta uses epsilon-greedy. Static hybrid uses greedy with no preference learning. All use identical starting worlds within seed. Development seeds 12000–12015 were separate from evaluation seeds 16000–16127 and all earlier benchmark seeds. A 25-interaction trajectory feeds multiple stopping policies without consuming extra exploration randomness. Optimizers share the same stopped state. Shortages or exhaustion can end a trajectory earlier.

Each evaluation arm has 128 paired worlds, 16 per recipient group and 32 per cue mode. Accurate cues identify a favored root, incomplete cues retain the root at confidence 0.45, misleading cues identify a low-utility root at 0.55 and absent cues supply nothing. Hidden values are used only to construct simulated profiles, feedback and evaluation labels. A confirmed second interest is available every third seed. Feedback noise SD is 0.14 unless varied. Additional 16-seed stress slices reduce noise, invert alternating judgments, force passes or early super-likes subject to operational rejections, constrain price to $12 or restrict initial supply to two, zero or four records. The four-item case can hit a shortage before exhausting cards.

A simulated manual comparator finishes after two positives or eight swipes, whichever comes first. No user study took place. The API logs actual finish actions separately with the current advisory reason. Measure excessive effort as more than 15 swipes. Premature means that continuing the same path to 25 or its terminal step increases mean utility by more than 0.10 using the same optimizer. This is a retrospective proxy. A fixed 25 policy has zero premature events by construction.

Utility is the mean over returned gifts, best is the maximum, both zero for an empty list. Precision@3 divides the number with hidden utility at least 0.60 by three. NDCG@3 uses gain 2^U - 1 and log2(rank+1) discount against the original feasible oracle, with absent slots zero. Simple regret subtracts best returned utility from best originally feasible utility. Hit indicates inclusion of any tied optimum. Skip regret and hit with no initial options. The oracle ignores later passes and family caps, creating a demanding comparator.

Similarity averages unordered pairs, diversity is one minus similarity, redundancy is the fraction above 0.65 and categories counts distinct primary roots. Use the common mixed measure even for alternative selectors. Pair metrics are undefined below two items. Unique is the fraction of lists without repeated families, including short lists. Retention is the fraction of all positive actions represented, conditional on at least one. Empty and incomplete mean zero and fewer than three, respectively. Violation counts include failed feasibility checks, rejected IDs or IDs outside the final mask. Runtime measures optimizer calls excluding HTTP. API timings are separate.

Report arithmetic means and normal 95% intervals using 1.96 times sample SD divided by square root of n, with differences taken within seed before aggregation. Correlated cells do not increase n. Intervals are descriptive with no multiple-testing correction. Net value is mean utility minus an assumed price per swipe times mean effort. The Pareto analysis minimizes effort and maximizes utility and diversity with at least one strict improvement required for dominance. All nine reference policies remained nondominated in three dimensions, including an exact tie. That frontier alone cannot choose a default.
