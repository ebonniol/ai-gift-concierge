# Phase 1 · Trend feasibility and experiment

Reviewed public documentation on 2026-12-30. No live social feed, account, scraping or platform dataset used. Unknown terms block ingestion, retention, combination and public reuse until verified. Limits may change. No paid tier authorized.

| Source | Signal, audience and time | Access, frequency and cost | Use decision |
|---|---|---|---|
| [TikTok Creative Center](https://ads.tiktok.com/business/creativecenter/) | Top Products ad popularity and engagement by market or category, hashtag and creator discovery. Advertising exposure is selective. Region and period filters depend on panel. No verified SKU mapping or complete archive | [Basic browsing](https://ads.tiktok.com/help/article/how-to-use-top-products) with additional login features. No approved automated endpoint, refresh SLA, quota or price established | Use for human feasibility review only. No confirmed retention, derivation, mixing, display or export grant. Avoid recording restricted figures |
| [Google Trends](https://trends.google.com/) | Regional relative search interest by query or topic. Seasonal US windows, sampled and normalized. No buyer demographics or sales. [API alpha](https://developers.google.com/search/apis/trends) offers five rolling years and consistent scaling from daily to yearly | Public web charts and [CSV export and attribution](https://support.google.com/trends/answer/4365538). Alpha requires acceptance. Credentials, quotas, cost and refresh SLA unresolved | Best first manual candidate. Analyze permitted exports in isolation with query, region, window, batch and Google attribution. Use official embeds where allowed. Confirm retention, joining and raw redistribution separately |
| [TikTok Research Tools](https://developers.tiktok.com/products/research-api) | Public video, hashtag and engagement data in covered markets. Video archive can lag live activity. Date-window queries, full history and exact delay unverified | Approved qualifying research project and institutional eligibility, client token. [FAQ](https://developers.tiktok.com/docs/en/research-api-faq/) lists 1,000 requests and up to 100,000 records daily. Fees unverified | Student status alone does not establish eligibility. Exclude from personal demo. No reuse, combination or storage assumed outside approved research |
| [YouTube videos.list](https://developers.google.com/youtube/v3/docs/videos/list) | Current mostPopular chart by region and video category, video statistics. No SKU history, fixed update SLA or representative consumer audience | API project and key for public data, OAuth for protected access. One quota unit per list call, project ceilings apply. No spending planned | [Policies](https://developers.google.com/youtube/terms/developer-policies) and [guide](https://developers.google.com/youtube/terms/developer-policies-guide) restrict derived metrics and blending. Refresh or delete applicable stored data within 30 days, observe deletion duties. No scoring, mirroring or redistribution. Revisit only approved displays |
| [Reddit](https://developers.reddit.com/) | Community posts, timestamps and discussion scores. Topic-level, self-selected audience, geography unreliable. Listings change continuously, no assured historical completeness | Obtain approval and OAuth. [Data API wiki](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki) describes 100 queries/min per eligible free client. Other uses may require separate terms | [Data API terms](https://redditinc.com/policies/data-api-terms) apply. Honor user deletions and termination obligations. No portfolio aggregation, cross-source metrics or republication assumed |
| [UCI transactions](https://archive.ics.uci.edu/dataset/352/online+retail) | Static UK retailer invoice quantities by stock code, 2010–11. No ongoing refresh | Free CC BY 4.0, no API key. Bounded local read | Attribution and changes required for adapted sharing. Use isolated aggregates. No Walmart SKU joins or customer records in demo |

## Import contract

scripts/trends.py defines a Provider.read interface returning validated observations. Manual JSON is implemented. Future authenticated adapters must check purpose, expiry, deletion and reuse rights before fetching. Keep credentials server-side. No permissions are inferred from successful validation.

Use data/processed/synthetic_trends.json as the generated example. Each JSON array contains one source with unique id and unique topic_id, at, metric, geography and window_hours tuples. Source-qualified topic_id may denote a product. Include name, kind (historical, seasonal or social), timezone-aware window end at, two-letter geography, positive window_hours, metric, nonnegative finite value or null, unit, normalization, url, provenance, access, retention, confidence in [0,1] and boolean synthetic. Use source synthetic only for simulations. Confidence 0 denotes no verified mapping. Real files stay under ignored data/raw. Validation reads without storing copies or computing scores. Retention text is descriptive, with no enforcement service.

## Experiments

![Synthetic daily trends](../figures/phase1_trends.svg)

The six fictional sequences span 12 daily slots each. There are 68 supplied rows, two explicit nulls and four absent slots. Missing values reset state. With alpha 0.5 the EWMA starts at the first known observation after a gap. Growth is current divided by previous minus one, undefined after zero. Acceleration is the change in growth. A trailing mean needs three complete observations.

| Scenario | Observation |
|---|---|
| Stable | Constant 20 produces EWMA 20 and zero growth after initialization |
| Viral | Last three points 50, 75, 100 average 75. Final growth 33.3% trails the previous 50% despite rising levels |
| Declining | Last three points 3, 2, 1 average 2 while the latest is 1 |
| Seasonal | Three four-day cycles peak at 60. Growth alone would repeatedly flag predictable peaks |
| Artificial spike | Day 6 jumps from 5 to 100. Mean 36.67 and EWMA 52.5. Day 7 EWMA remains 28.75 after return to 5 |
| Missing | Last value 9 is four days old at evaluation, beyond the 48-hour limit. Latest signal unknown |

The separate UCI prefix yielded positive-price, positive-quantity hourly totals of 602, 3261, 2926, 2300, 4167, 3240 and 2026 units. Final mean 3144.33, EWMA 2639.42 and growth −37.47%. Boundary hours may be partial. No demand or seasonality inference follows from this slice.

## Decisions to test later

Daily refresh by default, six-hour checks for approved fast signals only if the provider cadence and quota allow. Back off on errors, honor provider expiry first and suppress future, missing or stale observations. Candidate TTL is twice the cadence. Continue without a trend feature during outages. No scheduler is active.

Compare rolling smoothing with EWMA lag, seasonally adjusted residuals and persistent change points (e.g. CUSUM). Evaluate exponential recency decay with source-specific half-lives before expiry. Downweight noisy or poorly mapped sources only after calibration. Require persistence to reject spikes. Confirm changes across aligned independent signals only under explicit combination rights. No final weights selected.

## Product mapping

Require a verified namespaced ID for exact identity. The baseline lowercases and strips trailing s, requires at least two shared terms, two-thirds topic coverage and a common taxonomy leaf. Portable mini projectors maps to the synthetic portable mini projector as a candidate. A baking spatula remains unknown. Accessories can still pass. Later verify model, function, compatibility and required attributes, compare semantic retrieval against keywords and calibrate confidence on reviewed pairs. Consider 0.9 for substitute review and abstain below it until validated. Never infer exact equivalence from similarity.
