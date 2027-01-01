# Phase 4 handoff

**Provisional console default: hybrid advisory stopping with greedy maximal marginal relevance (MMR), diversity weight 0.10.** Use fixed preference updates with diagonal contextual UCB as the comparison reference. Keep fixed greedy available. No evidence here establishes a unique exploration winner.

## What the simulation supports

- In 128 paired fictional UCB worlds, hybrid plus MMR used 10.09 swipes on average, median 10. The rule advised review on evidence in 105 cases and at the 15-swipe cap in 23. It did not force completion.
- Compared with fixed 15 plus MMR, hybrid saved 4.91 swipes on average. Mean utility fell from 0.7404 to 0.7198. The paired change was -0.0206 +/- 0.0153 (approximate 95% half-width). Fixed 10 plus MMR yielded 0.7092, with a paired hybrid gain of 0.0106 +/- 0.0217. No established advantage over a 10-swipe budget.
- At the same hybrid stop, MMR improved diversity by 0.0880 +/- 0.0224 over straight ranking and changed utility by -0.0044 +/- 0.0077. Against joint enumeration it had 0.0366 less diversity but similar mean utility and lower optimization time. Premature frequency was 14.8% for MMR and 21.9% for joint under the continuation proxy.
- The joint selector remains useful for a stronger diversity objective. The [benchmark](phase4_benchmark_report.md) uses joint as the common experimental control. The UI recommendation reflects a post-experiment trade-off, with no tuning on final seeds. A future independent test is needed before adoption.
- The utility advantage of fixed 15 over hybrid MMR offsets 4.91 additional swipes only below an assumed cost of about 0.0042 utility units per swipe. This break-even comparison says nothing about actual shopper preferences.
- Decay improved final utility on misleading descriptions from 0.6523 to 0.6883 but reduced it on incomplete descriptions from 0.7655 to 0.7241. Keep the coefficient configurable. Confidence-only stopping always reached the UCB cap. Strong simulated contradictions lowered utility even when the policy recommended stopping.

The broad experiment shows why one metric is insufficient. Greedy, epsilon and UCB have different strengths across the eight groups. Weak, price-sensitive and trend-driven profiles remain challenging. The [sensitivity results](phase4_sensitivity_report.md) give the full group and parameter comparisons.

## Owner actions

No setup or external access is required on this machine. Review the [console instructions](../../README.md), try an early finish and continue, and compare methods on the same run. Decide whether the loss in utility at lower effort is acceptable and whether to prioritize a more diverse set. Actual shoppers have not been studied. Plan fresh evaluation before promoting these defaults.

No checkout, persistent gift-history writes, live integration or Phase 5 work. No push, deployment or changes to the external portfolio repository.
