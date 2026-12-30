# Phase 2 implementation and Phase 1 closeout

## Private worksheet

scripts/closeout.py joined 36 unique worksheet source_id values against the original historical primary root. All matched a listing. Treat labels as AI-assisted pending independent confirmation. Agreement was 20/35 definite labels (57.1%), 15 disagreements and one unsure. The earlier 32/35 agent result used different judgments on the same sample. Neither is an independent accuracy estimate. No classifier adjustments were made from these labels.

| Prediction | Worksheet | Count |
|---|---|---:|
| Fashion | Sports | 3 |
| Arts | Home | 2 |
| Technology | Travel | 2 |
| Kitchen, Beauty, Books | Other | 1 each |
| Travel | Kitchen | 1 |
| Games | Arts | 1 |
| Sentimental | Home | 1 |
| Gardening | Home, Games | 1 each |
| Arts | unsure | 1 excluded |

The ambiguous case was a pocket magnifier. Apparel versus activity and cameras versus outdoor use illustrate overlapping interests. Three examples per predicted root cannot estimate population performance. No private titles, full label file or customer data are needed for application startup.

## Eligibility

The separate local data/processed/eligibility.json records listing ID, reason flags and a default gate. Title and category checks returned 279 sensitive, 170 weapon-related, 37 medicinal, 19 medical and 8 other flags. Counts can overlap. Broad patterns such as hunting can overflag and keyword matching can miss risks. All 2,879 unreviewed historical listings are held back regardless of flags. Source records and taxonomy remain unchanged.

scripts/catalog.py retains the original 12 synthetic products and adds 228 designs from 60 product templates with themed variations. All 240 are eligible under the current heuristic and span the 12 roots. These are fictional listings, prices, inventory and delivery values. The console does not recommend products.

## Runtime

backend/conversation.py defines ten requested Pydantic types, parser, session reducer, clarification and mock provider. backend/api.py and backend/main.py expose the routes below. frontend/App.tsx and frontend/vite.config.ts provide a text console, editable optional speech, history, constraint and JSON inspection, reset and local proxy.

| Route | Input | Response |
|---|---|---|
| POST /api/sessions | Empty | 201 with token |
| POST /api/messages | X-Session header and shopper JSON | Updated ShoppingSession |
| POST /api/extract | Shopper JSON only | Stateless ExtractionResult |
| GET /api/session | X-Session | Current ShoppingSession |
| POST /api/reset | X-Session | Empty session with same token |
| GET /health | None | Existing health response |

Shopper JSON example `{"text":"My mom likes gardening, under $50"}`. Role defaults to user. Empty, whitespace-only, over 2,000 characters, unexpected fields or assistant messages return 422. Unknown tokens return 404. Keep tokens out of URLs. Session operations use a lock and a Store interface with an in-memory implementation. Each tab holds its own token in memory. Use a single local worker. Refresh starts a new conversation, while old state remains in the process until reset or shutdown.

See [method](phase2_extraction_methodology.md) and [results](phase2_evaluation_report.md). scripts/evaluate.py reads tests/development.txt and tests/heldout.txt. tests/test_conversation.py adds regression checks. Outputs and portfolio copies include the diagram and measured evaluation. No new dependencies, external model calls or deployment.
