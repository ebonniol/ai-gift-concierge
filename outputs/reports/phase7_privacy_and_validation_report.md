# Phase 7 privacy and validation | 2027-01-02

## Executed locally

Check | Observed result
---|---
Python pytest | 99 passed. One upstream Starlette/AnyIO deprecation warning
Vitest | 5 passed across two test files
Strict TypeScript and Vite production build | Passed. Separate storefront and consultation HTML and entry chunks
Phase 6 Chromium regression | Passed, including original gardening card sequence and shortlist, chat, swipe, resume, dates, profile and erasure
Phase 7 production preview in Chromium | Passed with separate shopper and reviewer contexts, fictional records and disposable SQLite
Static checks | git diff --check passed. No project lint script or configured Python linter was found

## Consultation and privacy probes

- A valid three-choice invitation opened independently. Its first vote and identical retry produced exactly one stored vote. A changed repeat returned 409. Out-of-range selection returned 422. Owner retrieval and export contained the comment and excluded the raw credential. The creation test checked that SQLite contained no raw invitation token.
- Both expired read and expired vote returned 410. Both revoked read and revoked vote returned 410. Missing token and foreign revocation were refused. Verified foreign guest and anonymous management isolation. Deleting either linked recipient or guest removed both tables' matching records. Four unsafe question fixtures were rejected.
- All 240 synthetic product projections had the expected three keys and matched representative tiles. None contained the tested currency, price, score, budget or listing-ID markers. Production preview checked public response fields, script payload markers, absence of the shopper entry and catalog request, absence of the fragment secret from reviewer request URLs and no-store on the response. The reviewer changed neither ranking nor owner state. The reviewer chose the planter and the shopper independently selected the gloves.
- Consultation width checks passed at 360, 390, 430, 768, 1280 and 1440 CSS pixels. Mobile captures at 390 × 880 show review, note editing and summary. Browser tests used reduced motion and native radio, button and form controls.

## Checkout and notes

- A $60-cap fixture returned an eligible subtotal. Changing the cap to one dollar, adding ownership or setting stock to zero separately blocked confirmation. Invalid fulfillment returned 422. Tested delivery and pickup, planned-to-given manual editing and subsequent exclusion of one given listing.
- In both temporary and saved-profile tests, two competing confirmations and an additional retry returned equal receipts. A conflicting method returned 409. Persistent history contained one planned row. The temporary test found zero shopper, recipient or gift rows.
- In Chromium the proxy accepted a real local confirmation then dropped its response. Retrying produced exactly one planned gift and no duplicate saved or given row. The submitted payload omitted the personal line. Manual writing and assisted editing worked. See the [150-case template evaluation](phase7_note_generation_evaluation.md).

## Remaining risks

This is a local demonstration. Anonymous manager access is session-limited. Possession of a link allows forwarding, anonymous votes can be repeated with different storage, and browser history or clipboard may retain the link. Reviewers can type sensitive text despite filters. Never use real personal data. Run a production security review before any external hosting. Add authenticated ownership where needed, server-wide abuse controls, retention jobs, response hardening, managed deletion of backups, content moderation and durable order coordination for multiple workers.

Physical-device SMS composers and native share sheets were not invoked. No actual text, payment, external model call, shipment or cross-device hosted test occurred. Screen-reader and browser-specific assistive testing, real network load, mobile device QA, exhaustive privacy analysis and human note evaluation remain open.
