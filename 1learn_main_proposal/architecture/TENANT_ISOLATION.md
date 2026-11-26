# Tenant Isolation Design (MongoDB)

## Current (code reading)
- `institutions` carry parent and `ancestorIds`; `institution_memberships` carry userId, institutionId, role, status.
- `courses.institutionId` is optional; courses without it remain accessible to any authorised caller ("legacy compatibility").
- Membership at a parent institution grants access to descendants (detail path). UNVERIFIED: whether courses carry
  `ancestorIds`; the list path matches `course.ancestorIds`, which may make list and detail disagree.
- Legacy admin is global by explicit compatibility (`allow_admin=True`).

## Proposal (additive; needs owner approval and a backup first)
1. Every tenant-owned document carries `scopePath`: the ids of all its ancestors including itself
   (platform, institution, campus, department, course), maintained by the service layer, never accepted from clients.
2. One multikey index on `scopePath` per tenant-owned collection plus the existing query fields.
3. List and search queries are built from `query_scope()`: `{"scopePath": {"$in": anchor_ids}}`, plus an owner or
   membership clause for SELF scope. Never fetch unscoped and filter afterwards.
4. Institution-less legacy records: decide explicitly (backfill to a legacy institution, or platform-staff only).
   No permanent silent bypass.
5. Out-of-scope reads return 404 so ids cannot be probed; the institution lookups in tenant.py currently differ (404 vs 403).
6. Revoking a membership removes access on the next request (sessions are checked server-side, so this is feasible).

## Required tests (two institutions A and B, plus a parent P of A)
Roles student, staff, guardian, institution admin, platform admin; operations read, list, search, update, export, download,
background job; cases: sibling institution, parent/child, revoked membership, suspended institution, institution-less record,
expired session. Each needs a positive and a negative case.

## Caveat
Transactions across documents need a replica set; confirm the deployment before relying on them.
