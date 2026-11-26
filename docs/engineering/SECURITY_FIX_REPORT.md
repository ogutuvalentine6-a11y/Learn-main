# Security Fix Report — Phase 3.1

## Independent verification

Git baseline:
- Branch: redesign/mobile-first
- HEAD: e02e9b071db4effe2c80773251cfe33f52ad089a
- Existing 302 tracked deletions, proposal/workspace untracked files and application changes were preserved.

## Three fixes traced

### 1. Legacy JWT rejection
- `apps/api/app/dependencies.py` now rejects tokens without `sid`.
- `apps/api/app/dependencies.py` now checks revokedAt, MFA state and expiresAt.
- Regression: `test_legacy_jwt_without_server_session_is_denied` and `test_expired_server_session_is_denied` passed.

### 2. Staff course resource assignment
- `apps/api/app/routers/resources.py` requires course assignment for staff course-scoped resource creation.
- `apps/api/app/core/tenant.py` provides course tenant and assignment enforcement.
- Regression: `test_unassigned_staff_cannot_create_course_resource` passed.

### 3. Membership revocation
- `apps/api/app/routers/institutions.py` revokes active membership and removes matching staff-course assignments for the exact institution and descendants.
- Regressions for revocation and sibling-institution preservation passed.

## Phase 4.2.1 additional fixes

- Student course quiz access now also invokes institution/course tenant authorization.
- Course resource downloads require enrollment plus course tenant authorization.
- Internal academic calendar events cannot be exposed anonymously by disabling `publicOnly`.
- Welfare staff ticket access is tenant-scoped, with backward-compatible handling for institution-less legacy records.
- Two independent test institutions can be created and cross-institution quiz access tested.

## Additional fixes

- MFA login and recovery endpoints are rate-limited.
- MFA pending sessions expire.
- Optional/required FastAPI dependencies enforce expiresAt.
- Production config rejects HTTP frontend URLs and requires secure cookie production settings.

## Phase 4.2.4 verification update

- The endpoint inventory was reconciled to 197 runtime HTTP operations, including direct `GET /health`. Its declared dependency classifications are not proof of effective tenant/object authorization.
- The backend test fixture now uses a fresh uniquely named local database, refuses an existing database, and does not drop databases.
- The isolated focused suite passed (89 tests) and the full backend suite passed (257 tests). Frontend typecheck and production build passed.
- Route-wide tenant isolation, route-wide policy enforcement, all-resource two-institution CRUD coverage, and production readiness remain unverified. See [Phase 4.2.4 execution evidence](./PHASE_4_2_4_EXECUTION_REPORT.md).
