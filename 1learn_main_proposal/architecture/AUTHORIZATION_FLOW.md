# Authorization Flow: target sequence against the current code

| # | Step | Current state (code reading) |
|---|---|---|
| 1 | Authenticate | IMPLEMENTED: cookie/bearer JWT with sid; server-side session, revocation, MFA-pending and expiry checks (dependencies.py) |
| 2 | Resolve principal | PARTIAL: legacy role string plus memberships and staff assignments from tenant helpers |
| 3 | Validate action/resource | PARTIAL: per route; engine coerces strings and denies unknowns |
| 4 | Resolve authoritative scope from the DB | PARTIAL: course -> institution lookups in tenant.py; institution-less records skip it |
| 5-7 | Grant, scope, context | IMPLEMENTED in the engine; used on a limited route family |
| 8 | Required approvals | MISSING: no access_grants/approvals collection seen |
| 9 | Deny early | IMPLEMENTED in the gated routes |
| 10 | Tenant filter inside the query | PARTIAL: course listings use accessible_course_ids_for_user; several admin and list queries are unscoped |
| 11 | Access data | n/a |
| 12 | Audit | PARTIAL: log_action records actor/action/target/meta; engine decisions are not recorded (shadow path is dead code) |

## Rules for new code
- Build Principal and TargetContext only from the verified session and database records, never from request fields.
- Use the same helper for list and detail so scope rules cannot diverge.
- Return 404 for out-of-scope records and 403 only when the caller may know the record exists.
- Record every deny and every sensitive allow with decision code, policy version and grant id.
