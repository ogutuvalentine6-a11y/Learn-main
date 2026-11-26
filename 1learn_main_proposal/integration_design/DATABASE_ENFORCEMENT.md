# Database enforcement design (not applied)

- Lists and searches take their filter from query_scope(): `scopePath` in the principal's anchor ids, plus an owner or
  membership clause for SELF. Apply it inside the Mongo query; never fetch and filter in Python.
- Tenant-owned collections gain `scopePath` and a multikey index. Migrations are additive and need a backup, a dry-run mode,
  and a rollback note. There is no migration tooling today (migrations folder empty).
- Single-document authorization reads load the record first, build the TargetContext from it, then call evaluate().
- Institution-less legacy records need an explicit decision (backfill or platform-staff only).
- Audit events are append-only: no update/delete path in application code, retention configured, write failures alert.
