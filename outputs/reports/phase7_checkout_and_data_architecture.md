# Simulated checkout and history

## Schema and writes

SQLite migration 3 adds invitations with unique token digest, manager reference, optional shopper and recipient foreign keys, UTC timestamps, revocation flag, question and price-free choices. Votes reference the invitation with a unique invitation/reviewer pair. Foreign keys cascade on deletion. A table rebuild preserves v2 gifts, expands the status constraint to include saved and recreates the recipient/date index. The fixture upgrade test retained an existing given record. Use the project database only for fictional records.

## Decision states

Action | Server behavior
---|---
Save idea | POST /api/checkout/idea validates shortlist membership and records saved for an enabled profile
Select gift | The Phase 4 endpoint selects in session. Explicit save with suggestions records selected and can promote a saved idea
Confirm simulation | POST /api/checkout/confirm creates or promotes to planned. No automated given transition
Edit history | The shopper may change to given or cancelled. Only given enters the existing ownership filter

The selected state can be transient. Saving with suggestions closes the active run as in Phase 5. To complete checkout directly, select and choose Simulated checkout. A saved idea in that run is promoted rather than duplicated. History is editable and separate shopping runs may legitimately record the same idea. A prior planned gift does not claim ownership.

## Revalidation and retries

POST /api/checkout/review and /confirm validate the session, active run and revision, current selection, shortlist membership and current fictional listing. The backend reconstructs given-item exclusions from the scoped database, advances the date when needed and calls the existing feasible function for budget, stock, delivery, exclusions, ownership and other eligibility constraints. The browser cannot supply prices, fees or an arbitrary fulfillment method. Pickup today is an explicit demo assumption for eligible in-stock fixtures. Delivery uses simulated listing days. Pickup never bypasses an earlier delivery constraint. Only item subtotal is available. No tax or service fee estimate is invented.

The process lock serializes same-session confirmation. For a saved recipient, BEGIN IMMEDIATE protects history reads and writes. The unique recipient/request key uses run plus product. The handler records the planned state and method, then memoizes the receipt under the run on its session binding. An identical retry returns that receipt, including when the first response was lost. A conflicting confirmation on the same completed run returns 409. Closing the server removes process-local capability and receipt state. Persistent history survives. This design targets a single process and does not promise distributed order idempotency. The no-profile path keeps only a temporary receipt. Neither path stores the gift note, charges a payment, reserves stock or delivers anything.
