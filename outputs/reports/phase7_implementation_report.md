# Phase 7 | Collaborative gifting and simulated orders

Phase 6 approved at 2f389e6. Ribbon keeps the existing React, Vite, TypeScript, FastAPI and SQLite stack. The ranking model, learning, feasibility rules, stopping thresholds, MMR selection, existing experiments and /analysis console are unchanged.

## Shopper flow

The final cards include imagery, theme, simulated delivery, price and relevant feedback. Select gift keeps a session decision. A saved-profile shopper may bookmark an idea without selecting it. Help me decide opens an optional consultation on the current shortlist. The owner can refresh votes, revoke a link, continue discovery or choose independently. Nothing adds a reviewer vote to preference evidence.

The checkout is a four-screen simulation followed by a completion panel. Review the selected item, choose a simulated method, write a note, review the subtotal and explicitly confirm. A shopper can go back before confirmation. No financial credentials, phone fields or delivery addresses are requested. The demo has no merchant or messaging integration.

## Implementation map

- backend/consult.py isolates invited reads and vote writes from creation, owner listing and revocation. The browser uses a separate consult.html and Review.tsx entry with a private request header and no shopper catalog import.
- backend/storage.py migrates the development database to v3. backend/memory_api.py extends export and gift states. backend/guest.py adds per-session receipts and an API referrer policy. backend/main.py registers both routers.
- backend/checkout.py recomputes eligibility and records simulated fulfillment. Storefront.tsx wires shortlist actions into Journey.tsx. People.tsx and Memory.tsx expose distinct history states. notes.ts runs entirely locally.
- tests/test_journey.py covers API contracts and migration. frontend/notes.test.ts and evaluate-notes.mjs exercise templates. scripts/phase7_browser.py runs frontend/phase7.mjs against the production build and disposable storage. An environment flag keeps Phase 6 screenshots unchanged during regression runs.

See the [gallery](../../portfolio/phase7.md), [authorization model](phase7_collaboration_methodology.md), [note evaluation](phase7_note_generation_evaluation.md), [checkout](phase7_checkout_and_data_architecture.md), [validation](phase7_privacy_and_validation_report.md) and [reproduction steps](phase7_handoff.md).
