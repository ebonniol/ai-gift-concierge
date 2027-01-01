# Phase 5 | Repeated synthetic shopping

Each arm uses 64 held-out recipients and six visits. Return means cover visits 2–6. Utility is the mean latent value of the initial or final MMR list. Repeats are slot fractions. Violations count over-budget or known-owned exposures across initial lists, swipes and final lists as a fraction. Alignment is the share of initial slots matching the dominant interest.

Arm | Initial | Final | Swipes | Final repeat | Violations | Alignment | Initial repeat | Dev initial | Dev final
---|---|---|---|---|---|---|---|---|---
none | 0.2745 | 0.5740 | 11.3344 | 0.0312 | 0.0000 | 0.2125 | 0.1177 | 0.3100 | 0.6777
confirmed | 0.4507 | 0.6729 | 9.7250 | 0.0000 | 0.0000 | 0.4260 | 0.0104 | 0.3746 | 0.6844
equal | 0.4670 | 0.7283 | 8.6000 | 0.0000 | 0.0000 | 0.4562 | 0.0104 | 0.4491 | 0.7413
weighted | 0.4871 | 0.7228 | 8.6500 | 0.0000 | 0.0000 | 0.4917 | 0.0104 | 0.4630 | 0.7401
decay | 0.4643 | 0.7058 | 9.2937 | 0.0000 | 0.0000 | 0.4479 | 0.0104 | 0.3803 | 0.7239
light | 0.3855 | 0.6987 | 9.9938 | 0.0000 | 0.0000 | 0.3083 | 0.0104 | 0.3796 | 0.7253
heavy | 0.4828 | 0.7157 | 9.5500 | 0.0000 | 0.0000 | 0.4906 | 0.0104 | 0.3280 | 0.7113
short | 0.4513 | 0.6711 | 9.7219 | 0.0000 | 0.0000 | 0.4271 | 0.0104 | 0.3688 | 0.6833
long | 0.4873 | 0.7236 | 8.7719 | 0.0000 | 0.0000 | 0.4917 | 0.0104 | 0.4408 | 0.7263
unreliable | 0.4030 | 0.6879 | 10.0594 | 0.0000 | 0.0000 | 0.3344 | 0.0104 | 0.3276 | 0.7226
verified | 0.4867 | 0.7091 | 9.0000 | 0.0000 | 0.0000 | 0.4906 | 0.0104 | 0.5128 | 0.7383
conflict | 0.4543 | 0.6859 | 9.5781 | 0.0000 | 0.0000 | 0.4323 | 0.0104 | 0.3806 | 0.7121
fast_drift | 0.4591 | 0.7181 | 9.3688 | 0.0000 | 0.0000 | 0.4396 | 0.0104 | 0.3714 | 0.7244
weak_cue | 0.4273 | 0.7012 | 9.7500 | 0.0000 | 0.0000 | 0.3760 | 0.0104 | 0.3410 | 0.7136
accurate_cue | 0.4996 | 0.7184 | 8.8719 | 0.0000 | 0.0000 | 0.5208 | 0.0125 | 0.4321 | 0.7288
global | 0.4855 | 0.7142 | 8.8656 | 0.0000 | 0.0000 | 0.4885 | 0.0104 | 0.4466 | 0.7374
correction | 0.5194 | 0.7100 | 8.8187 | 0.0000 | 0.0000 | 0.5500 | 0.0104 | 0.4825 | 0.7397
last_only | 0.4559 | 0.6915 | 9.5531 | 0.0000 | 0.0000 | 0.4344 | 0.0104 | 0.3732 | 0.7240
gifts_only | 0.3204 | 0.6349 | 11.0656 | 0.0000 | 0.0000 | 0.1844 | 0.0104 | 0.3527 | 0.7216

## Paired differences

Approximate 95% intervals use the recipient-level paired mean difference ± 1.96 standard errors. Visits within a recipient are averaged before comparison. Exploratory comparisons have no multiplicity adjustment.

Arm minus reference | Initial | Final | Swipes | Final repeat
---|---|---|---|---
gifts_only minus none | +0.046 [+0.033, +0.059] | +0.061 [+0.040, +0.082] | -0.269 [-0.443, -0.094] | -0.031 [-0.046, -0.017]
confirmed minus none | +0.176 [+0.133, +0.220] | +0.099 [+0.065, +0.132] | -1.609 [-2.315, -0.903] | -0.031 [-0.046, -0.017]
equal minus none | +0.193 [+0.159, +0.226] | +0.154 [+0.116, +0.193] | -2.734 [-3.293, -2.176] | -0.031 [-0.046, -0.017]
weighted minus none | +0.213 [+0.177, +0.248] | +0.149 [+0.111, +0.187] | -2.684 [-3.264, -2.104] | -0.031 [-0.046, -0.017]
decay minus none | +0.190 [+0.149, +0.230] | +0.132 [+0.097, +0.167] | -2.041 [-2.694, -1.387] | -0.031 [-0.046, -0.017]
weighted minus gifts_only | +0.167 [+0.136, +0.197] | +0.088 [+0.055, +0.120] | -2.416 [-2.962, -1.870] | +0.000 [+0.000, +0.000]
weighted minus decay | +0.023 [+0.009, +0.037] | +0.017 [+0.007, +0.027] | -0.644 [-0.912, -0.376] | +0.000 [+0.000, +0.000]
correction minus decay | +0.055 [+0.038, +0.072] | +0.004 [-0.005, +0.013] | -0.475 [-0.688, -0.262] | +0.000 [+0.000, +0.000]

## Visits

Visit | Arm | Initial | Final | Swipes | Alignment
---|---|---|---|---|---
1 | none | 0.335 | 0.712 | 10.859 | 0.214
1 | weighted | 0.335 | 0.712 | 10.859 | 0.214
1 | decay | 0.335 | 0.712 | 10.859 | 0.214
2 | none | 0.332 | 0.664 | 10.594 | 0.208
2 | weighted | 0.506 | 0.714 | 8.984 | 0.526
2 | decay | 0.506 | 0.714 | 8.984 | 0.526
3 | none | 0.286 | 0.580 | 10.875 | 0.208
3 | weighted | 0.525 | 0.747 | 8.125 | 0.573
3 | decay | 0.517 | 0.725 | 8.609 | 0.557
4 | none | 0.270 | 0.592 | 10.766 | 0.177
4 | weighted | 0.464 | 0.699 | 8.828 | 0.422
4 | decay | 0.420 | 0.688 | 9.625 | 0.344
5 | none | 0.242 | 0.516 | 12.219 | 0.208
5 | weighted | 0.450 | 0.737 | 8.734 | 0.411
5 | decay | 0.456 | 0.706 | 9.172 | 0.417
6 | none | 0.242 | 0.518 | 12.219 | 0.260
6 | weighted | 0.491 | 0.716 | 8.578 | 0.526
6 | decay | 0.422 | 0.696 | 10.078 | 0.396

## Drift and context

Eight recipients per group. Initial utility on return visits and after the fourth visit, when the correction becomes available.

Group | None | Weighted | Decay | Decay visits 5–6 | Corrected visits 5–6 | Weighted initial visits 1 through 6
---|---|---|---|---|---|---
stable | 0.277 | 0.671 | 0.663 | 0.663 | 0.705 | 0.462, 0.708, 0.714, 0.574, 0.716, 0.645
gradual | 0.318 | 0.436 | 0.412 | 0.381 | 0.692 | 0.274, 0.479, 0.431, 0.393, 0.354, 0.522
abrupt | 0.288 | 0.464 | 0.441 | 0.368 | 0.722 | 0.299, 0.632, 0.596, 0.258, 0.338, 0.495
incorrect | 0.215 | 0.374 | 0.268 | 0.282 | 0.601 | 0.230, 0.206, 0.340, 0.495, 0.314, 0.516
contradictory | 0.257 | 0.570 | 0.603 | 0.581 | 0.637 | 0.301, 0.624, 0.567, 0.669, 0.506, 0.482
ownership | 0.195 | 0.542 | 0.542 | 0.448 | 0.448 | 0.400, 0.701, 0.616, 0.497, 0.475, 0.421
occasion | 0.323 | 0.518 | 0.462 | 0.486 | 0.508 | 0.362, 0.363, 0.604, 0.489, 0.559, 0.575
missing | 0.322 | 0.322 | 0.322 | 0.302 | 0.302 | 0.354, 0.337, 0.329, 0.339, 0.336, 0.269

## Experimental design

Run python -m scripts.phase5_sim --dev, python -m scripts.phase5_sim and python -m scripts.phase5_reports from the root. Development seeds 21000–21007 and evaluation seeds 24000–24063 are disjoint. The gifts_only control was added after inspecting aggregate results to isolate ownership. All contrasts are exploratory.

Each seed chooses four distinct roots, item tastes and one of eight equally represented patterns. Six visits alternate birthday and Christmas every 160 days as scenario labels. Prices and products are simulated. Item utility is 0.08 plus 0.31 times fixed uniform taste, 0.52 times root affinity and 0.08 for a strong match under $50. Prior gifts score zero even when hidden. Independent per-visit draws shared across policies generate $70/$100/$130 caps, noisy feedback (Gaussian SD 0.13), and an inferred cue on 55% of visits with 60% nominal accuracy. Pass below 0.46 or when owned, super-like above 0.8, otherwise like. Fixed learning, diagonal UCB, hybrid advisory stop and MMR 0.10 apply throughout.

After scoring, the highest noisy final item becomes given. Ownership stress marks the whole list given. Missing history withholds both facts and gifts. Visit one adds a simulated confirmation with 85% nominal accuracy. Later conversation evidence has 12% wrong-topic probability (65% for contradictory profiles). Incorrect profiles start with a wrong confirmation and wrong first two cues when present. Selection is scoped by occasion. Gradual affinity interpolates between two interests. Abrupt profiles switch at visit four. Occasion profiles alternate favorites. Latent utility, confirmation draws and future visits are unavailable to runtime APIs. Common draws pair worlds while selections and hence later gifts can differ.

None hides all history, gifts_only retains exclusions at zero influence, and all other arms retain known gifts. Equal uses unit pending weights, weighted uses source reliability and confidence, decay adds a 180-day half-life. Sensitivities change decay one factor at a time. Light/heavy use 0.07/0.38 vs 0.18. Short/long use 45/720 days. Unreliable/verified change nominal confirmation accuracy to 50/100% except the forced incorrect group. Conflict raises wrong conversation probability to 55%. Fast drift multiplies gradual change by 1.8. Weak/accurate cue set 25/100% nominal accuracy. Global removes selection context and its shorter half-life. Correction replaces the confirmation after visit four with the current favorite. Last_only retains a single prior visit of pending evidence plus confirmations and gifts.

The simulator supplies structured signals directly with unit strength and selection confidence 0.75. Interactive capture uses strength 0.8, selection confidence 0.7 and extraction-specific values. Simulated feedback assumes willing review, one purchase-like outcome per visit and a small repeated catalogue. The benchmark measures budget and known ownership violations, not delivery performance. Utility, alignment and interaction effort are proxies. No estimate of retention, satisfaction or actual shopping outcomes follows.
