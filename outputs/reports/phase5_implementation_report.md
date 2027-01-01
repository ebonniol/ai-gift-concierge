# Phase 5 implementation | Local development

Phase 4 is approved. This change stops at persistent guest profiles, repeated visits and occasion management. No checkout, account, notification worker, collaborative flow, mobile redesign or hosted service was added.

## Shopping flow

1. Start the existing console without memory or explicitly enable SQLite storage. Create a fictional profile and choose Start gifting. Changing the review dropdown alone never changes the shopping target.
2. The chat checks names, nicknames and relationship aliases in the current guest's scope. A unique match can start a fresh context. Multiple matches and near-name hints require a choice. Choosing a profile starts fresh, so repeat any constraints from the ambiguous message. Start without saving suppresses matching until reset or another start. Profile changes, new chat messages and explicit resets clear incompatible runs.
3. Chat extraction, feasibility, swipe controls, advisory review and comparison methods remain available. The console uses fixed updates, diagonal contextual UCB, hybrid review at 5–15 swipes and MMR diversity 0.10. These are provisional console choices. Existing lower-level analytical settings remain available.
4. Save suggestions explicitly to create editable proposals. Alternatively finish, select and use the combined save action. It checks run ID and revision, records selected status and captures suggestions in one transaction. Both actions close the run. Review, change or reject individual topics. A selection never means the gift was delivered.
5. Add historical gifts by hand or edit a selected record to planned, given or cancelled. The shopper can record notes, reactions and an occasion label. Given items suppress exact IDs or titles. Repeated descriptions are flagged in the history. A future integration can implement PurchaseRecorder independently.
6. Enable reminders and enter birthdays, anniversaries, Christmas, graduations or custom dates explicitly. An annual date can omit its year. One-time dates need a valid year. Each enabled event contributes one next occurrence, previous gifts, saved ideas and up to three preliminary candidates. Starting it creates a fresh session with the occasion date. Set a budget or delivery requirement before relying on the preview.

## Code map

- backend/storage.py owns schema, transactions, migrations and owner checks. backend/guest.py binds anonymous chat capabilities to guest identity. backend/main.py installs the boundary.
- backend/memory_api.py exposes review, CRUD, calendar and portability. backend/longitudinal.py contains aggregation, initialization and date logic. backend/api.py, conversation.py and recommend_api.py connect chat and recommendations.
- frontend/Memory.tsx supplies the forms. App.tsx owns chat state. Recommendations.tsx shows the historical vector and explicit save action.
- tests/test_memory.py and scripts/phase5_smoke.py use disposable fictional profiles. scripts/phase5_sim.py and scripts/phase5_reports.py reproduce the [evaluation](phase5_longitudinal_evaluation.md). See [handoff](phase5_handoff.md) for commands and limitations.
