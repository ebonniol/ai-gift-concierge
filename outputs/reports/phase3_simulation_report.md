# Phase 3 simulation protocol

All profiles, exposures and product signals are fictional. No Walmart customer behavior was used.

## Controlled population

scripts/benchmark.py uses NumPy default_rng. Development seeds 0–15 and evaluation seeds 8000–8095 are disjoint. At each seed, all standard runs see the same generated world, product-level noise and constraints. The initial generator draws a permutation of roots, independent per-item tastes and one preferred design theme. An interest cue names the leading root with probability 0.7 or the last root otherwise. Every third seed also has a confirmed second interest. No demographic assumptions.

| Group | Hidden behavior |
|---|---|
| Focused | Two favored roots |
| Broad | Six favored roots |
| Unrelated | Three randomly selected roots without a common-interest requirement |
| Weak | Greater item noise and little weight on category |
| Dislike | Five nonpreferred roots receive a strong penalty |
| Price | Nonlinear price penalty and additional affordability passes |
| Owned | High probability of existing ownership |
| Trend | Additional sensitivity to simulated attention |

Each group has 12 evaluation seeds with six of each utility mechanism. Let A indicate a preferred category, D a preferred design, Z a uniform item taste, C price divided by $150 and T the synthetic signal with neutral missing value. The hidden score uses no learned weights or model predictions.

- Additive mechanism U = 0.09 + 0.31Z + 0.46A + 0.12D.
- Interaction mechanism U = 0.12 + 0.29Z + 0.24A + 0.27 A I(D or C < 0.45) + 0.14D.
- Weak profiles override U with 0.55Z + 0.2 + 0.1A. Disliked categories scale U by 0.12. Price-sensitive utility subtracts 0.38 C squared. Trend-sensitive profiles use 0.45U + 0.55T. Apply only the relevant group adjustment. Clip to [0,1] and set owned-item utility to zero.

Ownership probability is 36% in the ownership group and 3.5% elsewhere. Reveal alternating owned IDs to the filter. A random $90, $120 or $150 maximum bounds feasible items. Simulate feedback from U plus a fixed per-item normal shock with SD 0.14. Below 0.48 is pass, at least 0.78 is super-like and the remainder is like. Hidden ownership forces a pass. Price-sensitive profiles also pass above 45% of $150. Only the reasons condition reveals these labels. Shocks permit inconsistent choices across similar items. Repeat-item consistency was not tested.

## Runs and comparisons

41 configurations by 96 seeds yield 3,936 evaluation sessions and 98,400 simulated swipes. Checkpoints reuse each path at 5, 10, 15 and 25. The main grid crosses fixed, fractional Beta and online logistic with random, greedy, epsilon-greedy, diagonal UCB and posterior sampling. Four cold controls never adapt. Remaining experiments vary a single setting or model variant as recorded in the sensitivity report. Small and skewed subsets contain 132 and 148 listings instead of 240. Those changes also affect random assignments and feasibility, limiting causal comparisons.

For each checkpoint, independently inspect the highest five exploitation scores over the original feasible set including previously shown items. This is a diagnostic of preference learning. It does not model final choices, re-exposure or a production shortlist. The next-card policy instead suppresses all seen families. A cold ranker's diagnostic utility therefore stays constant.

## Metrics

| Report column | Definition |
|---|---|
| utility | Mean hidden utility of the diagnostic top five |
| precision | Fraction of the top five with U at least 0.60 |
| ndcg | NDCG@5 with gain 2^U - 1 and log2(rank + 1) discount relative to the feasible utility order |
| cumulative | Sum of best feasible U minus each shown U. The oracle can repeat its best product, making this an intentionally demanding bound that includes forced exploration cost |
| simple | Oracle U minus U of the highest exploitation score |
| error | Mean absolute gap between clipped exploitation score and U over feasible listings. A preference proxy, not parameter recovery or calibrated probability error |
| positive | Simulated likes plus super-likes divided by swipes |
| coverage | Distinct exposed primary roots divided by twelve |
| diversity | Fraction of the ten top-five pairs in distinct primary roots |
| violation | Violations among shown items and diagnostic top-five entries through that checkpoint, audited separately for synthetic status, price, stock and disclosed ownership. Other constraints tested separately |
| ms | Mean local selection plus numerical update milliseconds per swipe. Excludes initialization, HTTP, rendering, event serialization and simulation |

Means and sample SD are across seeds. Approximate 95% normal intervals use 1.96 times sample SD divided by square root of seed count. Contrasts use paired seed differences. Intervals describe Monte Carlo variation conditional on these assumptions, without multiple-comparison adjustment. Repeated checkpoints are correlated. Group results are descriptive. No real-world effectiveness inference is supported.

See the [benchmark](phase3_benchmark_report.md), [sensitivity report](phase3_sensitivity_report.md) and [full metric intervals](../../portfolio/evaluation/phase3_metrics.md).
