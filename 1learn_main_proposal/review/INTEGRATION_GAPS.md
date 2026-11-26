# Integration Gaps: policy engine vs. existing application

The engine (`policy_engine/`) is pure Python with no dependency on the app. Nothing is wired in.

## Data the engine needs but the app does not have
1. Institution / campus / department / course hierarchy. No collections or fields exist (F-02).
2. Per-user scope anchors (which institution/campus/course a user belongs to). `staffassignments` may hold course/staff data; contents UNKNOWN.
3. Guardian consent and verification fields (F-08).
4. Note and task collections with owner, visibility, shared_with (do not exist).
5. Server-side session state: MFA level, session age, purpose, approved grants (do not exist).
6. An approvals store for runtime grants (elevation, delegation, impersonation).

## Adapter work (new code, outside existing files)
- Principal builder: `UserInDB` + memberships + session -> `Principal`. Role mapping in PROPOSED_CHANGES.
- TargetContext builder: must read the record from Mongo and build a verified ancestor chain (`chain_verified=True` only from the DB).
- Query filters: translate `query_scope()` anchors into Mongo filters on an indexed ancestor-id array; per-row note/sensitivity conditions in the query.
- Audit: convert each `Decision` into a `log_action` entry (policy version, code, grant id), without returning internals to clients.
- Error mapping: `Decision.client_message` -> 404 or 403.

## Compatibility
- Existing `require_role` stays during transition. Plan: shadow mode (evaluate both, log disagreements, enforce nothing), then enforce route by route.
- IDs: the engine requires `[A-Za-z0-9_.:-]{1,128}`; Mongo ObjectId hex strings pass. Scope ids must be globally unique.
- Python 3.14: engine uses only the standard library; 85 isolated tests passed in the owner's run.

## Hidden dependencies still to inspect
- `services/rate_limiter.py` (storage, per-process or shared), `services/logger.py`, `models/staff_assignment.py`, `routers/admin.py` log coverage, `apps/web` auth middleware, `infra/monitoring` contents.
