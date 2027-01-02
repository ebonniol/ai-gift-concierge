# AI Gift Concierge

Eloy Bonniol (UC Berkeley Master of Analytics, Purdue Industrial Engineering graduate) is independently developing a mobile-first gift decision aid. The goal is to reduce search effort while respecting budget, fulfillment and uncertainty. Use a fictional retailer with an original interface and no suggestion of Walmart affiliation.

## Target journey

1. From the storefront, open the assistant. Accept chat or dictated input, extract recipient details, occasion, preferences and constraints and clarify ambiguity.
2. Generate cold-start candidates from descriptions, historical popularity and suitable time-aligned signals. Show one product card at a time with pass, like and super-like actions. Optionally collect reasons such as ownership, style or cost.
3. Adapt rankings and decide when evidence is sufficient. Offer three distinct feasible gifts, explain any shortfall and let the shopper choose, continue or share a price-free shortlist.
4. Help draft a personal note, simulate checkout and log the selection. Support persistent profiles, history, recurring occasions and opt-in reminders. Separate temporary needs from enduring preferences and direct responses.

## Analytical program

Compare keyword and semantic retrieval, content-based and hybrid ranking. Investigate Bayesian updates, online logistic regression and contextual bandits for exploration versus exploitation. Assess confidence, stopping rules, diversity and hard budget and delivery filters. Compare occasion-specific signals against persistent ones. No method selected. Measure relevance, feasibility, interaction burden, regret and latency using the [evaluation plan](docs/methodology/evaluation.md).

## Provisional architecture

Responsive React, TypeScript and Vite client with possible PWA support. Python FastAPI and Pydantic service with later data processing and ranking modules. Consider Pandas, NumPy, scikit-learn, SciPy, Sentence Transformers or optimization tools only when justified. See [record contracts](docs/data/contracts.md) and [guest portfolio requirements](portfolio/README.md). Phase 0 validates independent processes only.

Future options include bundles, multi-recipient budget allocation, authorized external discovery and equivalent-product matching.

## Approved Phase 1 direction

Prioritize historical Walmart US products in USD, aiming for 1,000-5,000 usable records across broad categories. Enrich only with authorized retail data. Add explicitly synthetic products only where needed for gaps or a rights-safe public demonstration. Display real data and images only with confirmed rights. Simulate inventory and fulfillment.

Combine source attributes and interpretable taxonomy rules with optional reviewed AI enrichment later. Explore historical, seasonal and emerging social trends separately. Any demographic priors must remain weak, simulated and subordinate to recipient evidence. Study UCI and Amazon separately from the catalog and each other.

## Phase 2 local conversation contract

Support editable typed or optional browser-dictated input, session-local extraction, selective clarification, corrections and reset. Preserve possible persistent preferences separately from session exclusions. Candidate data expires with development state. Use validated USD cents and session-relative dates. Return a structured snapshot for future retrieval. No recommendations or profile writes yet. See [method](outputs/reports/phase2_extraction_methodology.md).

## Approved Phase 3 scope

Use categorical and semantic product representations and weighted hybrid initial ranking after hard feasibility checks. Separate shopping constraints, confirmed profile information and session preference vectors. Support pass, like and super-like with optional pass reasons. Compare fixed updates, Bayesian preferences and online logistic regression independently from random, greedy, epsilon-greedy, contextual UCB and posterior sampling policies.

Bound trend influence through configurable caps. Use reproducible simulations, benchmarking, sensitivity tests and component removals. Keep fictional experiments separate from local historical Walmart evaluation, which requires approved listings and permitted use. No swipe-derived fact becomes permanent automatically.

The technical console supports next-card exploration and score inspection. See [formulas](outputs/reports/phase3_recommendation_methodology.md) and the [Phase 3 handoff](outputs/reports/phase3_handoff.md).

## Phase 4 decision support

Recommend when to review gifts using observable evidence and stability. Shoppers can finish early, continue, refine or reset. Build up to three individually feasible alternatives from liked, super-liked and eligible unseen listings. Keep explicit passes out, enforce unique design families, revalidate constraints and explain differences without predicting recipient satisfaction.

Compare fixed and adaptive stopping with ranked, MMR and bounded joint selection. Session choices remain temporary. No checkout or permanent history. See the [implementation](outputs/reports/phase4_implementation_report.md) and [trade-offs](outputs/reports/phase4_handoff.md).

## Phase 5 guest memory

Allow opt-in persistence for a returning browser. Keep temporary constraints local, separate proposals from confirmed facts and filter known given items. Support editable profiles, annual or one-time events, in-app previews, calendar downloads, export and erasure. Preserve the Phase 4 console defaults and analytical alternatives. See [implementation](outputs/reports/phase5_implementation_report.md). Stop before checkout, sharing, accounts and deployment.

## Phase 6 shopper experience

Ribbon is the consumer entry at /. Keep Home, Gift Assistant, Recipients and My Gifts available on mobile and desktop. Support gesture, button and keyboard discovery. Keep recommendation settings and measured results in /analysis. Preserve feasibility, stopping and consent. See [design](outputs/reports/phase6_ux_design_report.md).

## Phase 7 decision completion

Support optional anonymous opinions using expiring, revocable invitation links with price-free snapshots. Keep selection independent of votes. Offer local editable templates or a manual gift note. Revalidate before confirming simulated pickup or delivery. Store only planned history with consent. Preserve independent temporary use and the analysis route. See [implementation](outputs/reports/phase7_implementation_report.md).
