# Recommendation methodology

![Feature representation](../figures/phase3_features.svg)

## Feasibility and representation

For each request, compute a Boolean mask before selection. Exclude noneligible products, unresolved conflicts, dates or amounts, non-USD or missing prices, prices outside inclusive bounds, missing stock, infeasible simulated delivery, blocked categories and exact owned or gifted IDs or titles. A requested category list restricts candidates to its union. Phase 2 represents an approximate maximum with a flag. This version conservatively enforces that amount as a ceiling too. A bare interest is not a hard requirement. No silent relaxation. An empty response distinguishes infeasibility from already explored families and returns reason counts and possible next steps.

The sorted sparse map has 69 numeric columns on this catalog. Primary root uses one-hot encoding. Interest tags and taxonomy paths are multi-hot. Price is clipped at 20,000 cents and divided by 20,000. Include band, gift attributes, occasion, orientation, brand, quality, popularity and trend with unknown indicators. Source provenance remains on the underlying record. Titles and prices are simulated, taxonomy and gift flags inferred, stock and five-day delivery fictional. Unknown gift attributes are not negative evidence.

For token w, IDF = 1 + ln((1+N)/(1+df(w))). Multiply by term count and normalize each sparse vector to unit length. The lexical score is cosine similarity between title/path/available description and positive topic terms. Hybrid similarity averages that score with cosine on the corresponding taxonomy concepts when both are available. Use the available representation alone if necessary. This provides domain synonym mapping without a downloaded encoder. Representation comparisons change the initial preference and text channels while retaining the common adaptive feature space.

## Scoring

The confirmed profile supplies likes, dislikes and gift IDs through a read-only contract. Conversation candidates and their confidence remain local. Constraints are independent. For each matched root, map signed evidence q to (1+q)/2, conservatively taking the minimum signed match. No match gives 0.5. The strongest negative wins a conflict within the same root. Support for confirmed preferences is available in code and simulation. The demo supplies no stored data.

Base B = clip(sum(w_j s_j)/sum(w_j) + cap (2T - 1), 0, 1). Default weights for preference, text/concept similarity, occasion, popularity and novelty are 0.46, 0.22, 0.12, 0.12 and 0.08. Missing signals use a neutral midpoint with source missingness retained. Content uses the first two terms only. Other cold baselines use a seeded uniform score or the popularity channel alone. No demographic signal is used.

The Phase 1 series are assigned to fictional records by index solely for stress tests. Stable, viral, seasonal, declining, spike and missing series use the last available observation at a fixed simulated cutoff. T = 0.5 + (v/100 - 0.5) * confidence * reliability * 2^(-age_hours/24). Simulated mapping confidence is 0.85 and reliability 0.9. Null, future or over-48-hour data contributes zero change. Default cap 0.06 and maximum 0.15. The cap applies before the adaptive score. No source is fetched.

## Preference updates

![Update flow](../figures/phase3_learning.svg)

Let x be a nonnegative unit-length vector of tags, taxonomy paths, price band, known gift attributes and recipient match. Weights start at zero. Feedback is a shopper proxy. Like reward is +0.7 and super-like +1, one weighted observation each. A plain pass gives -0.275. Category or style gives -0.55, other gives -0.1925. Ownership, price, similar and occasion passes suppress the family without learning a general dislike. Evidence accumulates x squared for nonzero signals. Magnitudes are configurable.

- Fixed updates use w' = clip(w + eta r x, -1, 1), eta = 0.8.
- Fractional Bayesian updates start independent Beta(a,a), a = 1. Distribute mass m_j = |r| x_j / max(1,sum(x)). A positive observation multiplies the working likelihood by p_j^m_j, a negative by (1-p_j)^m_j. Increment alpha or beta by m_j. Signed weight is (alpha-beta)/(alpha+beta). Variance of p is alpha beta / ((alpha+beta)^2 (alpha+beta+1)). Credit sharing is a heuristic fractional likelihood. Correlated features and a single product judgment do not identify individual causal effects.
- Online logistic uses p = sigmoid(clip(w dot x, -30, 30)), y = 1[r>0]. Update w by eta (|r|(y-p)x - lambda w), with lambda 0.015. Zero reward skips the update. The binary experiment equalizes positive actions and sets negative magnitude to one, retaining reason discounts. No probability calibration claim.

![Bayesian update](../figures/phase3_bayes.svg)

## Selection versus ranking

Exploitation score S = B + 0.55 times w dot x, with tanh((w dot x)/2) replacing the dot product for logistic. S is a ranking index and can exceed the unit interval. Rank by S without exploration for inspection. Only the next card receives exploration adjustments. Shown design families are suppressed by stripping fictional theme prefixes, so the demo has 69 distinct exposure families. This does not catch every possible substitute.

![Policy comparison](../figures/phase3_exploration.svg)

Random samples uniformly among remaining records. Greedy maximizes S. Epsilon-greedy randomizes with probability 0.15. Diagonal contextual UCB adds 0.3 sqrt(log(t+2) sum_j x_j^2/(1+evidence_j)). This is an uncertainty heuristic, not a full covariance linear bandit bound. Thompson-style selection adds 0.3 x dot 2(p_sample - posterior_mean), drawing independent Beta features. Centering avoids counting the estimated mean twice. The auxiliary fractional posterior is shared by the exploration policies even for fixed or logistic learners. No final shortlist or stopping threshold is produced.
