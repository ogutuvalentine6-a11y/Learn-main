# RBAC/ABAC Architecture (describes the engine now in apps/api/app/policy_engine, policy version 2.0.0)

Evidence: code reading (Steps 13-15). Nothing executed against the app. Status words: IMPLEMENTED (in code), PARTIAL, MISSING.

## Model
ALLOW = GRANT and VERIFIED_SCOPE and CONTEXT. Pure Python, no DB, clock injected (`now`), any internal error denies.
- GRANT: base role grants (default-deny table) or an approved runtime Grant (expiring, scope-anchored, purpose-bound,
  approver must differ from the principal, never able to write the audit log). Nobody holds IMPERSONATE by role.
- SCOPE: the principal's role-allowed anchors must appear in the target's DB-verified, root-first, strictly descending chain;
  SELF requires an owner/member/guardian relationship. Empty anchors or an unverified chain deny.
- CONTEXT: active/verified account, active tenant, sensitivity rules (strong MFA, fresh session, explicit purpose),
  note visibility rules (personal notes owner-only, no override), guardian relationship plus consent, separation of duties.
- Decision: internal fields for the audit log; clients get `client_message` (404 when existence must be concealed, else 403).
- Lists: `query_scope()` returns the anchors / self filter the service must translate into the database query.

## Role mapping used by the live code
student -> STUDENT, staff -> LECTURER, admin -> PLATFORM_ADMIN (not GLOBAL_SUPER_ADMIN), guardian -> PARENT.
GLOBAL_SUPER_ADMIN is not mapped from any legacy role and should be assigned deliberately to named people.

## Live status (IMPLEMENTED vs PARTIAL)
- Engine is an enforcing deny gate only on quiz detail/start and course resource create/download
  (`require_policy_and_course_access`). Elsewhere legacy `require_role` plus tenant helpers decide. Legacy admin stays global.
- PARTIAL: the gate builds the principal's anchors from the target's own chain, so its scope check passes by construction;
  real isolation comes from the legacy membership helpers. Courses without institutionId skip the gate. Sensitivity is always INTERNAL,
  owner is None, any enabled MFA maps to HARDWARE, and guardians cannot pass it (no SELF anchor).
- Dead code: `policy_adapter.py` (Role shadowed by typing.Literal; no router calls it).
- MISSING: approvals/grants store, route-wide policy parity matrix, decision audit records, tests covering the app copy.

## Open decisions for the owner
1. One canonical engine copy (workspace, _security_proposal and the app copy exist).
2. Which routes move from legacy checks to the engine first, and the parity tests that gate each move.
3. Whether legacy admin stays global or splits into PLATFORM_ADMIN and scoped institution admins.
