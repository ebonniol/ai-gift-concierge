# Phase 1 · Data audit

## Historical US catalog

Acquired 2026-12-30 via the [Kaggle download](https://www.kaggle.com/datasets/promptcloud/walmart-product-data-2019). [Metadata](https://www.kaggle.com/api/v1/datasets/view/promptcloud/walmart-product-data-2019) identifies PromptCloud and CC0. The [waiver](https://creativecommons.org/publicdomain/zero/1.0/) covers rights the contributor can waive. No independent clearance of third-party descriptions, trademarks or media. Keep raw and processed files private. No direct retailer fetches.

ZIP 14,308,028 bytes. CSV 45,653,183 bytes, 30,000 rows × 14 columns. SHA-256 d0f2c29b29a5ce8f91c55b07a00d383307b6b73043892832f7e685d348586936. Snapshots from 2019-12-18 06:00:28 through 2019-12-19 09:07:26 UTC. US context from publisher. USD inferred, no currency column.

| CSV fields | Interpretation and observed quality |
|---|---|
| Uniq Id, Product Url, Gtin | Strings, all populated and unique. All 30,000 Gtin values equal the URL listing key after query removal. Treat as source IDs only |
| Crawl Timestamp, Available | Offset datetime and historical boolean text, no blanks. 27,928 TRUE and 2,072 FALSE. Availability discarded |
| Product Name, Description, Brand | Text, respectively 0, 53 and 557 blanks. No dedicated image column |
| Item Number, Package Size, Postal Code | Strings with 21,125, 30,000 and 30,000 blanks respectively |
| Category | Pipe-delimited text, 17 blank. Sports & Outdoors leads with 11,038 rows |
| List Price, Sale Price | Decimal text, no blanks, 396 zero values each. Store positive cents only. Reject invalid sales, leave invalid list prices unknown |

NFKC normalization, whitespace cleanup and case folding for name audit found 309 repeated occurrences beyond first names. No duplicate listing IDs. Keep separate listings even for identical names. 322 selected titles have explicit size or pack hints. No verified parent IDs, so variant_of remains null. No UPC merges.

| Stage | Count |
|---|---:|
| Raw | 30,000 |
| Invalid sale price removed | 396 |
| Health, Baby and Household Essentials roots excluded to reduce incidental matches | 8,560 |
| Remaining without rule match | 4,253 |
| Eligible | 16,791 |
| Hash-ordered cap of 400 per primary branch | 2,879 retained |

Historical file 100% real listings with inferred attributes and simulated logistics. Separate demo 12/12 fictional. No historical prices in the demo. Among selected listings, 1,559 below $25, 816 from $25 to below $75 and 504 at least $75. Minimum, lower quartile, median, upper quartile and maximum by floor-index order statistics are $0.35, $10.99, $22.86, $49.99 and $7,900. Retain extremes for review. This sample is unsuitable for current price or availability claims.

![Selected counts](../figures/phase1_catalog.svg)

## Other catalog candidates

- [Bright Data sample](https://github.com/luminati-io/Walmart-dataset-samples) lists walmart-products.csv and advertises over 1,000 products including pricing and currency fields. GitHub metadata API returned 403. No verified reuse license. If rights are obtained, download that file via GitHub's file view to data/raw/walmart-products.csv for separate schema review. No ingestion enabled.
- [Walmart I/O](https://www.walmart.io/) requires [program onboarding](https://www.walmart.io/onboarding) and app credentials. [Terms](https://www.walmart.io/termsandcondition) and indexed affiliate excerpts do not establish permission for this use. No application, fee, API calls or sample file. Revisit contract and display rights before onboarding.
- For both, US relevance is plausible only. File size, exact counts, snapshot, ID validity, types, price coverage, categories, descriptions, images, missingness and variants have not been audited.

## Separate analytical sources

[UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), D. Chen, [DOI](https://doi.org/10.24432/C5BW33), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Read only a 512,000-byte stream prefix and first 2,000 worksheet data rows across eight columns. The outer archive stores XLSX directly. A first deflate attempt failed, then the worksheet itself was decompressed. Kept aggregates only. Observed 97 distinct invoice field tokens and 1,049 stock field tokens. Shared strings were not resolved, so token counts are provisional. Positive quantities with positive GBP prices provide a short activity trace. See [comparison](phase1_trend_feasibility.md). Complete invoices could support basket analysis, item popularity, time splits and held-out new-item tests. The prefix cannot establish seasonality or reliable benchmarks. Full source spans only about one annual cycle and includes wholesale activity.

[Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) card only. Publisher reports 571.54M reviews, May 1996–September 2023. User, parent ASIN, rating, timestamp and metadata could support review popularity, seasonal patterns, chronological ranking and metadata-based cold starts. No complete purchase baskets or exposure log. Download deferred pending rights and bounded category selection. No measured Amazon statistics. Keep all three namespaces separate. None measures recipient intent.
