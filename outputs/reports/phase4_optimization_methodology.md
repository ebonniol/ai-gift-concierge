# Three-alternative shortlist optimization

![Selection process](../figures/phase4_optimization.svg)

## Candidate set

Keep final eligibility separate from swipe availability. Include previously liked and super-liked IDs and viable unseen listings, even when their family cannot be shown again during exploration. Remove passes. Owned, similar, category and style rejections suppress their family. Price rejection removes that listing and equal or more expensive family variants only. Other passes remove only the item. Recheck stock, price, USD market context, delivery, ownership, suitability, category restrictions and unresolved hard constraints immediately before presenting results. New requests discard obsolete runs. Gifts are independent alternatives with individual budget checks.

Let F be the surviving listings and G the design families from Phase 3. Define normalized relevance r_i = (1 + tanh(2(S_i - 0.5)))/2 for exploitation index S. Add b_i = 0.08 for a like, 0.16 by default for a super-like, zero otherwise. Define q_i = (r_i + b_i)/(1 + max(0.08, super bonus)). These are decision weights, not purchase probabilities.

The reference ranking takes the three highest q representatives of distinct families. For MMR and enumeration, seed the bounded pool P with the leaders of the best three families, then favor positive items in quality order and fill with remaining leaders and variants by quality. Cap at 18 unique IDs by default. This preserves capacity for three alternatives where possible. All positives enter F, but many positives may exceed the bounded pool.

## Similarity

For different families, mixed similarity is 0.20 interest-tag Jaccard + 0.15 taxonomy-path Jaccard + 0.15 Jaccard of known positive gift attributes + 0.40 TF-IDF cosine + 0.10 min(price)/max(price). Empty attribute unions give zero overlap. Same-family similarity is one. Category-only and lexical-only comparisons drop the other channels. Family exclusion remains mandatory in every method. Hard families identify themed variants but cannot guarantee every functional duplicate is recognized. Cross-category text similarity can still contribute to redundancy.

## Alternatives

MMR starts at highest quality, then maximizes (1-d)q_i minus d times maximum similarity to any selected gift, excluding used families. At each step an empty selection has zero penalty. Deterministic quality order breaks ties. This greedy method pays attention to the closest item.

For the joint model let K = min(3, number of feasible families). Index unordered pairs i < j in P. Binary x_i selects a listing and binary y_ij means both items are chosen. Define pair distance D_ij = 1 - similarity and redundancy R_ij = max(0, similarity - 0.65).

Maximize

    (1-d) / K * sum_i q_i x_i
    + d / choose(K,2) * sum_{i<j} (D_ij - 0.25 R_ij) y_ij

subject to

    sum_i x_i = K
    sum_{i in family g} x_i <= 1                      for each g
    x_i <= feasible_i                                 for each i
    y_ij <= x_i, y_ij <= x_j, y_ij >= x_i + x_j - 1
    x_i, y_ij in {0,1}

For K = 3, enumerate all triples from the ordered pool, masking repeated families and selecting the first maximizing combination. There are at most 816 triples at 18 candidates and 9,880 at the allowed cap of 40. There is no external solver dependency. Enumeration is exact only on P. A low-scoring item outside P could improve diversity. No hard category quota was imposed because multiple meaningful options can share a root. When K < 3, return the best representative per remaining family or none and explain the shortage. This fallback does not claim exact pair optimization.

The development comparison used d = 0.22. Reducing d to 0.10 gave a better balance on those 16 development worlds (joint utility 0.719 versus 0.689 and diversity 0.668 versus 0.754). This choice was frozen before held-out scoring. The sensitivity grid includes both settings. The [handoff](phase4_handoff.md) recommends a provisional selector based on the separate evaluation. No permanent stopping threshold is approved.

![Relevance and diversity](../figures/phase4_diversity.svg)

The console presents price, inferred root and design, recorded actions, matched topics, applicable occasion and available synthetic trend. It names the other designs and prices to help comparison. It does not claim recipient approval. Recorded positive evidence can influence quality even for the static learner. Raw exploitation weights and shortlist quality have different scales.
