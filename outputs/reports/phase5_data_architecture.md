# Phase 5 data architecture

## Choice

Storage | Benefits | Costs
---|---|---
Browser local storage | Simple offline prototype | Script-readable records, per-origin loss, no central ownership checks or transactional relational model
SQLite | Portable file, atomic constraints, inexpensive local setup | Single writer, persistent disk required, application-enforced tenant scope
Hosted PostgreSQL | Shared durable service, concurrent writers and optional row policies | Operations, access control, migrations, backup lifecycle, network and service costs

The development API creates private/guests.sqlite3, overridable with GIFT_DB. Repository and Unit protocols isolate transactions from handlers. Schema version 1 creates five tables. Version 2 indexes owner/name, evidence time, gift date, event month/day and expiry. PRAGMA user_version advances within each BEGIN IMMEDIATE migration. Newer schemas are refused. Each connection enables [SQLite foreign keys](https://sqlite.org/foreignkeys.html) and secure deletion. Exceptions roll back. The implementation takes immediate transactions even for scoped reads. It favors simple consistency over throughput.

## Logical records

- Shoppers have an opaque ID, unique guest digest, UTC creation and expiry, memory and reminder flags, IANA zone, policy, historical weight and half-life.
- Recipients reference the shopper and contain a display name, optional nickname, relationship, optional age and created/modified UTC instants.
- Preferences and evidence share a row keyed by a random ID. Recipient, independent session reference, source and topic are unique together. Source, occasion context, signed polarity, strength, confidence, first/last observation and status describe provenance. A partial unique index allows one confirmed value per literal topic. Confirmation edits a proposal in place. The original unedited payload is not retained as an audit log.
- Gifts have a recipient-scoped unique request ID, optional demo listing ID, title snapshot or description, optional occasion text, date, status, notes, reaction and timestamps. Replaying a key returns the first row. Use PUT for corrections. Occasion labels survive deletion of a calendar entry.
- Occasions store kind, month, day, optional year, annual flag, lead days, reminder flag and timestamps. Calendar dates are civil dates. Observations use ISO UTC instants. Child references cascade on deletion.

Read the [contracts](../../docs/data/contracts.md) and [profile diagram](../figures/phase5_structure.svg). Session tokens, transcripts and swipes live in process memory. Only structured, deliberately saved evidence survives restarts.

## Future hosting

Use a durable volume and a single API process locally. An ephemeral filesystem loses records. The process lock and in-memory conversation store do not coordinate replicas. Before scaling, replace the repository with pooled transactions, bind authenticated identities server-side, use database-level tenant policies as defense in depth, move ephemeral sessions to a shared expiring store, serialize schema upgrades and test restore, retention and migration rollback. Protect backups and propagate erasure. A scheduled service would need separate channel consent, local-date checks, cancellation and an atomic deduplication key per owner, event, occurrence and lead. No scheduler runs here.
