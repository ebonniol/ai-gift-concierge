# Phase 3 sensitivity and ablations

Each row changes the indicated setting from beta-epsilon except learning-rate and binary experiments, which use logistic-epsilon. Same seed index within each pair. Differences for resized catalogs also include a changed candidate population. Delta is utility@5 minus control at 25 swipes with an approximate paired 95% interval half-width.

![Sensitivity](../figures/phase3_sensitivity.svg)

![Trend](../figures/phase3_trend.svg)

| Run | Change | 5 | 10 | 15 | 25 | Delta |
|---|---|---:|---:|---:|---:|---:|
| repr-one | {'encoding': 'one'} | 0.5752 | 0.6071 | 0.6143 | 0.6288 | 0.0021 +/- 0.0134 |
| repr-multi | {'encoding': 'multi'} | 0.5752 | 0.6071 | 0.6143 | 0.6288 | 0.0021 +/- 0.0134 |
| repr-text | {'encoding': 'text'} | 0.5541 | 0.6012 | 0.6199 | 0.6350 | 0.0083 +/- 0.0272 |
| no-conversation | {'quality': 0} | 0.5690 | 0.6178 | 0.6454 | 0.6687 | 0.0421 +/- 0.0307 |
| accurate | {'quality': 1} | 0.6742 | 0.6846 | 0.6840 | 0.6846 | 0.0579 +/- 0.0279 |
| poor | {'quality': 0.25} | 0.4638 | 0.4866 | 0.5106 | 0.5264 | -0.1003 +/- 0.0347 |
| slow | {'learner': 'logistic', 'rate': 0.15} | 0.5655 | 0.5693 | 0.5722 | 0.5718 | -0.0309 +/- 0.0152 |
| fast | {'learner': 'logistic', 'rate': 2} | 0.5919 | 0.6174 | 0.6337 | 0.6379 | 0.0352 +/- 0.0207 |
| weak-prior | {'prior': 0.2} | 0.6002 | 0.6419 | 0.6528 | 0.6619 | 0.0352 +/- 0.0265 |
| strong-prior | {'prior': 5} | 0.5663 | 0.5682 | 0.5748 | 0.5710 | -0.0556 +/- 0.0233 |
| explore-more | {'epsilon': 0.45} | 0.5704 | 0.5921 | 0.5994 | 0.6154 | -0.0113 +/- 0.0140 |
| no-noise | {'noise': 0} | 0.5840 | 0.6071 | 0.6211 | 0.6329 | 0.0063 +/- 0.0161 |
| high-noise | {'noise': 0.32} | 0.5746 | 0.5877 | 0.5888 | 0.6027 | -0.0240 +/- 0.0162 |
| binary | {'learner': 'logistic', 'super_reward': 1, 'positive': 1, 'negative': 1} | 0.5811 | 0.6016 | 0.6171 | 0.6147 | 0.0120 +/- 0.0153 |
| equal-like | {'super_reward': 0.7} | 0.5774 | 0.5917 | 0.5997 | 0.6166 | -0.0101 +/- 0.0091 |
| no-trend | {'trend': 0} | 0.5794 | 0.5911 | 0.6152 | 0.6141 | -0.0126 +/- 0.0182 |
| high-trend | {'trend': 0.15} | 0.5781 | 0.5918 | 0.5999 | 0.6229 | -0.0038 +/- 0.0185 |
| small | {'catalog': 'small'} | 0.5717 | 0.5811 | 0.5877 | 0.5933 | -0.0334 +/- 0.0462 |
| skew | {'catalog': 'skew'} | 0.5717 | 0.5896 | 0.5952 | 0.6003 | -0.0264 +/- 0.0394 |
| no-reasons | {'reasons': False} | 0.5864 | 0.5978 | 0.6104 | 0.6300 | 0.0034 +/- 0.0090 |
| no-learning | {'learner': 'none'} | 0.5609 | 0.5609 | 0.5609 | 0.5609 | -0.0658 +/- 0.0237 |
| no-semantic | {'semantic': 0} | 0.5752 | 0.6071 | 0.6143 | 0.6288 | 0.0021 +/- 0.0134 |

## Additional diagnostics at 25

| Run | precision | ndcg | cumulative | error | coverage | diversity | violation |
|---|---:|---:|---:|---:|---:|---:|---:|
| repr-one | 0.6458 | 0.6708 | 12.0266 | 0.2929 | 0.7604 | 0.1583 | 0.0000 |
| repr-multi | 0.6458 | 0.6708 | 12.0266 | 0.2929 | 0.7604 | 0.1583 | 0.0000 |
| repr-text | 0.6562 | 0.6690 | 12.2025 | 0.1731 | 0.7865 | 0.3750 | 0.0000 |
| no-conversation | 0.7417 | 0.7185 | 12.2523 | 0.2460 | 0.7969 | 0.2510 | 0.0000 |
| accurate | 0.7208 | 0.7303 | 11.5191 | 0.2248 | 0.7613 | 0.1208 | 0.0000 |
| poor | 0.4854 | 0.5468 | 12.3854 | 0.2201 | 0.7335 | 0.1490 | 0.0000 |
| slow | 0.5333 | 0.6006 | 12.5633 | 0.1932 | 0.8333 | 0.1437 | 0.0000 |
| fast | 0.6542 | 0.6728 | 11.8377 | 0.2017 | 0.7795 | 0.1604 | 0.0000 |
| weak-prior | 0.7146 | 0.7047 | 11.8326 | 0.2522 | 0.7344 | 0.1562 | 0.0000 |
| strong-prior | 0.5333 | 0.5994 | 12.5246 | 0.1939 | 0.8255 | 0.1458 | 0.0000 |
| explore-more | 0.6167 | 0.6540 | 12.4574 | 0.2146 | 0.8220 | 0.1542 | 0.0000 |
| no-noise | 0.6375 | 0.6724 | 11.8796 | 0.2140 | 0.7535 | 0.1323 | 0.0000 |
| high-noise | 0.5917 | 0.6391 | 12.2636 | 0.2363 | 0.7222 | 0.1135 | 0.0000 |
| binary | 0.6188 | 0.6547 | 11.9731 | 0.1911 | 0.7986 | 0.1458 | 0.0000 |
| equal-like | 0.6146 | 0.6543 | 12.0042 | 0.2132 | 0.7587 | 0.1521 | 0.0000 |
| no-trend | 0.6146 | 0.6463 | 12.2889 | 0.2215 | 0.7457 | 0.1250 | 0.0000 |
| high-trend | 0.6437 | 0.6575 | 12.1145 | 0.2129 | 0.8507 | 0.2240 | 0.0000 |
| small | 0.5625 | 0.6471 | 11.8704 | 0.2122 | 0.8116 | 0.1625 | 0.0000 |
| skew | 0.5896 | 0.6630 | 12.6149 | 0.1965 | 0.8681 | 0.2885 | 0.0000 |
| no-reasons | 0.6479 | 0.6702 | 11.8709 | 0.2153 | 0.7622 | 0.1333 | 0.0000 |
| no-learning | 0.5104 | 0.5874 | 12.7147 | 0.1912 | 0.8385 | 0.1542 | 0.0000 |
| no-semantic | 0.6458 | 0.6708 | 12.0266 | 0.2929 | 0.7604 | 0.1583 | 0.0000 |

## Interpretation

Accurate cues help and incorrect ones anchor the ranker. Removing the conversation can outperform a noisy cue after 25 swipes. A weaker prior adapts faster. The lexical comparison uses TF-IDF over title and taxonomy paths, while hybrid adds category expansion. One-root and multi-root comparisons coincide on this single-root demo. No claim about multi-label generalization follows. Trend effects depend on the synthetic population and cap. Reason availability shows no clear advantage here. Price and ownership still require distinct semantics. Catalog changes also remap fictional signals and draws, so size and skew comparisons are exploratory.

## Synthetic trend checks

scripts.trend_check recomputes the following on the unchanged demo. At the last window the viral projector score moves from 0.6901 to 0.7360 for a technology enthusiast and 0.2700 to 0.3159 for someone who hates technology. The same small boost preserves a large preference gap. Explicit exclusions are hard filters. The spike SKU on day index 5 rises from 0.3864 to 0.4323 for the enthusiast, then falls to 0.3451 at index 11. The stale SKU stays at 0.4308 with or without the term. The term is bounded but does not detect manipulation.

## Utility at 25 by simulated group

Twelve profiles each. Read as diagnostics only.

| Group | Fixed UCB | Beta epsilon | No conversation | No trend |
|---|---:|---:|---:|---:|
| focused | 0.7511 | 0.7101 | 0.7076 | 0.7617 |
| broad | 0.7437 | 0.6515 | 0.7474 | 0.6354 |
| unrelated | 0.7402 | 0.7462 | 0.7290 | 0.7358 |
| weak | 0.5597 | 0.5790 | 0.5979 | 0.5880 |
| dislike | 0.7357 | 0.6337 | 0.7328 | 0.6315 |
| price | 0.6664 | 0.5958 | 0.6077 | 0.5747 |
| owned | 0.5875 | 0.5039 | 0.5881 | 0.4696 |
| trend | 0.5812 | 0.5931 | 0.6393 | 0.5162 |
