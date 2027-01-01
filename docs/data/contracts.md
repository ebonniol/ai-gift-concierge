# Proposed records, version 0

All rows require id (unique opaque string), source (dataset/version or actor system), origin (catalog, historical, shopper, recipient, external or synthetic) and observed_at (UTC ISO 8601). Optional ingested_at, source_id, evidence reference and supersedes_id support audits. Synthetic overrides origin even when a simulated actor plays a real role. Keep separate stores by origin and namespace external IDs. Fields ending in _id reference the corresponding record unless explicitly external.

| Record | Additional required fields | Optional fields | Validation |
|---|---|---|---|
| Product snapshot | title, category_id | description, price_minor, currency, image_url, market, stock, delivery_date | Pair nonnegative integer price with ISO currency. Unknown price cannot satisfy hard cap. Verify image rights and freshness |
| Category | name, taxonomy_version | parent_id | Acyclic hierarchy |
| Gifting attribute | product_id, tag, value, method | confidence, reviewer | Record inferred tags separately from source facts |
| Recipient | alias, owner_id (private account) | persistent_preferences with evidence IDs, exclusions, consent_at | Minimize personal data. Require confirmation for persistent updates |
| Occasion | recipient_id, kind, local_date, timezone | recurrence, reminder_offset_days, opted_in | No reminders without opt-in |
| Session | recipient_id, started_at, mode | occasion_id, ended_at, seed | Separate guest and simulation runs |
| Requirements revision | session_id, revision, hard_rules, soft_preferences | max_price_minor, currency, deadline, region, unresolved_fields | Session only. Pair cap and currency. Clarify conflicts before ranking |
| Swipe | session_id, product_id, result_id, actor_role, action | reason, shown_rank | Shopper proxy. Allow pass, like, super_like. A pass for cost or ownership gives no blanket negative tag labels |
| Recommendation item | session_id, requirements_id, run_id, product_id, rank, model_version, stage | score, explanation, propensity, seed | Unique positive rank per run. Log exposures and recheck constraints |
| Gift history | recipient_id, session_id, product_id, selected_at, checkout_mode | occasion_id, delivered_at | Selection is a shopper action. Simulated checkout never confirms delivery |
| Recipient response | gift_history_id, recipient_id, response | consented_note | Require direct recipient evidence. Exclude simulated responses from real labels |
| Trend observation | term, region, window_start, window_end, value, scale | category_id, query_batch | Compare like scales only. Window must end before scoring |

The single fictional product in data/fixtures/products.json exercises scalar fields only. Its category is a stub. Future ingestion should quarantine broken links, record currency rounding rules and retain unknown values separately from zero.

## Phase 2 runtime subset

The Pydantic types in backend/conversation.py represent transient snapshots, not durable rows. ShoppingSession holds a server date, active GiftRequest, asked fields, role-labeled messages and the latest ExtractionResult. Budget limits are USD cents. Candidate preferences have polarity, confidence and origin. Only confirmed stored inputs can have persistent scope. No durable writes occur. See the [API](../../outputs/reports/phase2_implementation_report.md).

## Phase 3 runtime subset

ProfileReader provides confirmed likes, dislikes and prior gift identities without any write operation. Engine holds the session-specific candidate mask, derived context, feature weights, uncertainty evidence and current exposure. SwipeEvent carries an opaque run identifier, listing ID, UTC timestamp, action, optional reason, policy, version, pre-feedback rank and score, signed reward and event sequence number. Record these as shopper judgments only. See [API details](../../outputs/reports/phase3_implementation_report.md).

## Phase 4 transient decisions

A decision uses the opaque run_id plus a monotonically increasing revision. Status records swipe step, meaningful evidence, positive count, stable ranks, parameter change, uncertainty, perturbation robustness, coverage and stop reason. A finish event records the chosen method, item IDs, explicit reason, contemporaneous suggestion and step. Shortlist items include simulated price, relevance, feedback bonus, adjusted quality, diversity and explanation. Selection references a currently listed ID and belongs only to the current run. See the [lifecycle](../../outputs/reports/phase4_implementation_report.md).

## Phase 5 private routes

All paths below are relative to /api/memory. POST /consent with consent true sets an HttpOnly guest cookie. GET the root for settings and profiles, PUT /settings to replace settings, GET /export to download JSON or DELETE the root to erase. GET and POST /recipients list and create. GET, PUT and DELETE /recipients/{id} read the nested profile, replace identity fields or delete. POST to preferences, gifts or occasions under the profile. PUT or DELETE a child by ID. Preference PUT requires a decision and topic. Gift POST requires a unique request_id and status. Dates use ISO civil dates or event month/day with optional annual start year.

Use POST /api/sessions for a new X-Session capability. POST /start with recipient and optional event, or an empty object for temporary use. POST /capture without a body to propose preferences, or with run_id and revision to also save a current selection. GET /upcoming returns enabled events. GET /calendar/{id} exports ICS. Use the same guest cookie throughout. Invalid state can return 409, invalid fields 422, no guest 401 and missing or foreign records 404. See [schema](../../outputs/reports/phase5_data_architecture.md).
