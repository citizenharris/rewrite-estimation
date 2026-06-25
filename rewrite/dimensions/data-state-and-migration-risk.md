# Data state and migration risk

## What it measures

The weight of the data the rewrite must carry forward: schema complexity, volume, live traffic profile, business logic
resident in the database tier, derived state, compliance baggage, and downstream consumers. This is the dimension the
pipeline sees least of, and the one most likely to derail an otherwise sound rewrite plan.

## Why it drives cost

Stored procedures, triggers, and views are a second codebase, often in a language the rewrite team cannot read fluently.
Live-traffic migration demands dual-write, backfill, and cut-over protocols - weeks of plumbing the rewrite scope rarely
accounts for upfront. Derived state - materialised views, search indexes, denormalised caches - must be reproduced
consistently across the cut-over or behaviour will drift in ways users will notice. Dirty data encodes unspoken business
rules: respect them, or break user trust. Compliance constraints (PII, PHI, audit logs, right-to-be-forgotten) narrow
migration options before you have begun.

Migrations themselves are a cost driver. Hand-managed schema changes, drifted environments, or one-way migrations with
no rollback path turn the rewrite cut-over into a high-risk event with no rehearsal.

## What to look for

### Stores and topology

- Persistent store kinds in play: relational, document, key-value, search, queue-as-store, event store, blob, analytics
  tap.
- Polyglot persistence - the more stores, the more migration projects.
- Connection pool configuration, read-replica patterns, sharding hints.

### Schema and migrations

- Migration tooling: Flyway, Liquibase, Alembic, Rails migrations, Knex, Prisma. Read history - clean linear evolution,
  or accidents on top of accidents?
- Migration scripts committed to the repository (versioned and ordered) versus applied by hand by DBAs (untracked).
- Auto-applied on deploy, or manual gate? Rollback ("down") migrations present and tested, or one-way only?
- Expand/contract patterns used for zero-downtime changes - or are breaking changes routine?
- Long-running migration safety: online-schema-change tooling (`gh-ost`, `pt-online-schema-change`, `pg-online`) used on
  big tables, or are table locks accepted?
- Feature flags coupled to migrations (read-old / write-both / cut-over)?
- Migration ordering - sequential numbering, hash-based, or timestamp - and whether environments drift.

### Data access style

- ORM versus raw SQL: SQLAlchemy, Hibernate, ActiveRecord, EF Core, Prisma, TypeORM - or raw SQL strings.
- Raw SQL spread: scattered through the codebase (hard to port) versus centralised in a repository layer (portable).
- Schema files: `schema.sql`, `*.prisma`, ORM model files used as source of truth, DDL dumps.

### Database-resident logic

- Stored procedure references: `CALL` / `EXEC` patterns, committed `.sql` files, PL/pgSQL or T-SQL bodies.
- Triggers, views, functions, scheduled jobs inside the database.

### State outside the primary store

- Caches: read-through (safe to wipe) versus state-bearing (unsafe to wipe).
- Common hidden-state patterns:
  - Session state - a wipe means mass logout.
  - Rate-limit counters - a wipe opens a burst window.
  - Idempotency keys - a wipe risks duplicate processing.
  - Unique-job or distributed locks - a wipe risks double execution.
  - Computed-once derived data - a wipe means recompute cost or a behaviour gap.
- TTL discipline - visible and intentional, or keys that "live forever until someone clears them"?
- Cache used as source of truth anywhere? Flag explicitly; the rewrite must surface this to a durable store.
- Other derived state: search indexes, materialised views, denormalised reads.

## Manual investigations and client questions

- Production data volume - rows per major table, total bytes.
- Live traffic profile - can writes be stopped during cut-over, or must the rewrite dual-run?
- Stored procedure, trigger, and view inventory, including size. Often hidden from the repository entirely; ask DBAs
  directly.
- Is there a DBA team separate from the developers? Different release cadence?
- Data quality - known dirty data, NULL conventions, denormalised mess, orphan rows.
- Compliance: PII, PHI, PCI, GDPR, audit logs, retention policies.
- Backups and restore tested? Recovery point and recovery time objectives.
- Reporting, BI, or ML taps off the production database - downstream consumers that break on schema change.
- Replication topology: read replicas, multi-region, write fan-out.
- Scope question: does "rewrite" mean a new schema, or a schema-preserving translation? The difference is an order of
  magnitude in cost.
- Who owns migrations - developers, DBAs, or a split? What is the approval workflow?
- Migration failures in the last 12 months - count and root cause.
- Drift between dev, staging, and production schemas.
- Cache-loss drills ever rehearsed? What broke last time the production cache was flushed?
- Cache warm-up cost on cold start - minutes, hours, or days?
- Any business reports or SLAs that depend on cache hit rate, not just database correctness?

## Pipeline shortcuts

If available, these accelerate the evidence-gathering above:

- TDD pipeline: no direct coverage.
- `rewrite-risk` pillar: `data-layer-inventory` (primary signal - data store topology, schema management, ORM versus raw
  SQL, database-resident logic, state outside the primary store). This category is gated on the tagger introducing
  `persistence` and `data_schema` roles; until then, evidence gathering for this dimension is fully manual.

## Verdict rubric

- **🟢 contained.** One database, ORM-managed, clean linear migrations (versioned, auto-applied, rollback-tested), no
  stored procedures, modest volume, cut-over window available, no downstream taps. Caches read-through with TTLs and
  wipe-safe.
- **🟡 guarded.** Some stored procedures but documented; moderate volume; manageable migration; some derived state;
  known compliance constraints with established patterns. Migrations mostly versioned but with occasional hand-runs.
  Cache holds some derived state, recoverable.
- **🔴 open-ended.** Business logic concentrated in stored procedures; high-volume live traffic with no cut-over window;
  polyglot stores; reporting taps; heavy compliance. Migrations hand-managed, environments drifting, no rollback path.
  Cache holds session, lock, or idempotency state with no durable backstop.
- **⚪ blind.** No database, DBA, or data team access; cannot inspect production schema, volume, or cache contents.
