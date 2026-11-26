# Tenant Isolation Report

## Phase 3 updates

- FastAPI dependencies now require server-side sessions and reject legacy JWTs without `sid`.
- Staff sessions are linked to course assignment and institution membership by the tenant helper.
- Institution revocation removes matching staff-course assignments.
- Session and assignment/resource routes now include targeted tenant regressions.

## Implemented boundary

Learn-main now has additive MongoDB collections for:

- `institutions`, with parent, kind, country and ancestor chains.
- `institution_memberships`, with exact user/institution membership, role and status.
- Institution fields on courses.

## Enforcement

- Cross-tenant parent/child cycles are rejected.
- Membership changes are audited.
- Revoked memberships are excluded from tenant resolution.
- Legacy platform `admin` remains global by explicit compatibility behavior.
- Non-admin institution access requires exact membership or a verified ancestor relationship.

## Forward compatibility

Existing courses without `institutionId` remain operational, not silently reassigned. Destructive migration is not performed.

## Phase 3.1 independent verification

- 195 API routes are inventoried from source.
- Only 13 router files contain institution/membership or course tenant helper references.
- Staff-course assignment checks are reused in resources, modules, quizzes, attendance, timetable, live sessions and assignments.
- Membership revocation removes exact institution and descendant course assignments; it no longer removes sibling institution assignments.
- Cross-institution and revocation regressions passed in the isolated test database.

## Phase 4.2.2 policy-enforced course coverage

- Quiz detail and start use the combined tenant/policy guard.
- Course resource create/download use the combined tenant/policy guard.
- A sibling-institution resource and quiz denial test passed.
- Policy chain currently includes global, institution and course scope nodes.

## Phase 4.2.1 cross-institution verification

- Two institutions, course enrollment and sibling-quiz isolation test passed.
- Student course quiz access also invokes course tenant authorization.
- Welfare ticket access now distinguishes exact and descendant institution scope.
- Internal calendars require staff/admin authorization when public-only filtering is disabled.

## Phase 4.2 cross-role verification

- 246 backend tests passed in the definitive suite.
- Guardian assignment/live-session regressions passed.
- General community thread feed regression passed.
- Sibling institution membership behavior remains separately tested.

## Remaining isolation work

- Complete tenant enforcement for student records, academic records, staff records, guardian data, payments/finance administration and reports.
- Add institution identifiers to all tenant-owned resources.
- Add tenant-aware list query helpers for every resource.
- Test parent, child, sibling and unrelated institution access paths.

## Phase 4.2.3 implementation evidence

- Assignment create, list, detail, submission, delete, submission-list and grade paths now resolve the parent course and require active institution access where the course has an institution. Staff access also requires an active course assignment. Unscoped lists filter candidate courses through the same checks.
- Attendance marking, slot/date reads, student reads and course summaries now resolve and authorize the parent course. Student self-queries are limited to paid enrollments whose course scope remains accessible. Marking validates the enrolled student's active institution membership before any batch write.
- Payment initiation and student verification now require access to the course associated with the transaction. Webhook metadata must match the pending payment's persisted student/course; its amount and currency must match the stored charge before enrollment is changed.
- New regression tests exercise Institution A staff against Institution B assignments and attendance, plus payment webhook metadata redirection.
- These changes do not cover every API operation or every resource family. Guardians, exports/reports, uploads/storage, finance administration, notifications and background processing remain outside this phase's verified matrix.

## Phase 4.2.4 current status

- The test fixture was changed to require an explicit isolated-test authorization, a fresh uniquely named local database, and an absent-database check. It no longer drops a database. The full suite ran against `learn_test_4f2a7c8d31b64905a6de9213b708cf44`; 257 tests passed, and the database was not deleted.
- Additional checks now cover guardian links, student finance/analytics visibility, notifications, course resources, and learning session/progress/quiz/review paths alongside the earlier assignment, attendance, upload, and payment changes.
- The runtime endpoint inventory contains 197 operations, including `GET /health`. It lists declared auth dependencies; it does not establish a tenant filter for every query.
- Route-wide query/ownership verification and exhaustive two-institution resource-family tests remain incomplete. In particular, finance administration, exports, student/staff records, welfare legacy records, provider storage objects, and background processing are not certified.
- Institution-less legacy records still require explicit classification and a non-destructive migration plan.

See [Phase 4.2.4 execution report](./PHASE_4_2_4_EXECUTION_REPORT.md) and [the 197-operation inventory](./PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md) for current evidence and limitations. No route-wide isolation claim is made.
