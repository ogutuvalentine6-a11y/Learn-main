# Testing and Verification Report

## Phase 2 evidence

- Backend compile: passed.
- Frontend TypeScript check: passed.
- Next.js production build: passed.
- Complete backend suite: 232 tests passed in 173.19 seconds.
- Authentication/institution/security targeted suite: 23 tests passed in 19.92 seconds.
- Institution tests cover hierarchy creation, membership activation/revocation, course scoping and hierarchy cycles.
- Security tests cover anonymous session access denial, unpaid submission denial, URL validation and unassigned staff upload denial.

## Test database

Tests require `LEARN_ALLOW_DESTRUCTIVE_TEST_DB=1`, force `DATABASE_NAME=learn_test`, and reject non-local MongoDB hosts. Existing test fixtures clear only the test database.

## Phase 4 verification

- Authoritative backend startup: `apps/api/main:app` reached `/health` successfully.
- OpenAPI source: 162 paths, 196 operations from the live authoritative app.
- Full backend suite: 243 passed in 169.23 seconds.
- Frontend typecheck: passed.
- Next.js production build: passed, including `/mfa` and `/student/security`.
- Backend compileall: passed.

## Phase 3 verification

- Full backend suite: 239 tests passed in 166.17 seconds.
- Targeted auth/institution/security/assignment suite: 32 tests passed after final compatibility correction, then membership revocation individual test passed separately.
- Frontend TypeScript and Next.js production build passed.
- Current recursive reassessment: 334 directories, 115 empty directories.

## Remaining verification

- End-to-end browser tests for login/reset/institution UI.
- Live backup and isolated restoration test.
- Full route-level cross-tenant matrix.
- Privileged MFA and session-elevation tests.
