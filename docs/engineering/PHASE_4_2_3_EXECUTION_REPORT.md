# Phase 4.2.3 — Platform-Wide Tenant Isolation and Authorization

> **Status update:** This is the historical Phase 4.2.3 report. Its “tests not run” and destructive-fixture statements are superseded by the isolated test harness and results in [Phase 4.2.4](./PHASE_4_2_4_EXECUTION_REPORT.md).

## Verdict

**Partially implemented; not security-complete.** This phase adds shared institution/course membership enforcement to assignments, attendance and upload flows, and binds payment verification to persisted payment ownership and provider charge details. It does not establish route-wide tenant isolation or complete policy enforcement.

## Preservation

- Initial branch: `redesign/mobile-first`.
- Initial HEAD: `e02e9b071db4effe2c80773251cfe33f52ad089a`.
- The initial worktree was already dirty: it included tracked deletions and extensive untracked application, documentation, proposal, archive and backup content.
- A baseline status snapshot and hashes of existing present tracked files were recorded under `/tmp/learn_phase423_baseline/`.
- No reset, clean, stash, commit, push, deployment, migration, external service call or database operation was performed by this phase.
- Existing changes were preserved; no empty directory was deleted or filled with a placeholder.

## Source changes

- `apps/api/app/core/tenant.py`
  - Added reusable active direct/ancestor membership validation for a specified user.
  - Added course-to-user membership resolution for student records.
- `apps/api/app/routers/assignments.py`
  - Added parent-course membership checks across create/list/detail/submit/delete/submission-list/grade paths.
  - Staff require course assignments; students require paid enrollment; unfiltered student/staff lists filter course IDs through course authorization.
- `apps/api/app/routers/attendance.py`
  - Added course membership and staff-assignment checks across marking, staff reads, summaries and student detail.
  - Student self-service attendance is constrained to paid enrollments in currently accessible institutions.
  - Attendance batch writes validate each enrolled student's active institution membership before writing.
- `apps/api/app/routers/payments.py`
  - Requires access to the persisted course on payment initiation and verification.
  - Verification binds provider reference, amount and currency to the stored payment.
  - Webhook metadata must match stored payment student/course; charge amount/currency must match; success update is conditional on pending state.
- `apps/api/app/routers/uploads.py`
  - Requires parent-course membership before material signatures, student upload signatures or upload records; retains staff assignment and paid-enrollment checks.
- Tests authored/updated:
  - `apps/api/tests/test_assignments.py`
  - `apps/api/tests/test_attendance.py`
  - `apps/api/tests/test_institutions.py`
  - `apps/api/tests/test_notification_wiring.py`
- Updated engineering evidence:
  - `docs/engineering/PHASE_4_ROUTE_INVENTORY.md`
  - `docs/engineering/TENANT_ISOLATION_REPORT.md`
  - `docs/engineering/POLICY_ENFORCEMENT_REPORT.md`
  - `docs/engineering/REMAINING_GAPS.md`
  - `docs/engineering/PHASE_4_2_3_EXECUTION_REPORT.md`

## Authorization matrix and tests

The route inventory documents 195 router operations and `/health`; its authentication labels are heuristic, not operation-level authorization proof. This phase added a verified matrix subset for assignments, attendance, payments and uploads, including relevant collections and query/write boundaries. Guardian, finance administration, analytics/exports, student/staff record management, notifications, and background processing remain explicitly unverified.

Two-institution tests were authored for:

- Staff assigned to a Tenant B course but only an active Tenant A membership: assignment create/list/detail/delete denied.
- The same cross-institution staff relationship: attendance read and mark denied.
- Cross-institution staff material upload and student upload signature/record operations denied.
- Signed payment webhook metadata pointing to a different student: payment remains pending and enrollment is not marked paid.

## Verification results

- `git diff --check`: passed for tracked changes; final whitespace/conflict scan performed on the touched untracked source files as well.
- Python syntax/compilation: passed; compiled all nine modified Python source/test files in memory with Python 3.14.7 (no bytecode or database changes).
- Backend tests: **not run**. `apps/api/tests/conftest.py` explicitly calls `drop_database("learn_test")` and clears all collections per test. The task forbids deleting test databases, so tests were not run.
- Frontend typecheck/build: not run; no frontend files changed.
- Live Paystack, Cloudinary, production MongoDB, and background-worker behavior: not exercised.

The written regression tests are therefore not counted as passed. A safe, non-destructive test database strategy and an available Python analysis/runtime environment are prerequisites for runtime verification.

## Remaining release blockers

- Full route-by-route auth, role, institution, ownership, collection, query-filter and test matrix for all registered operations.
- Guardian institution/relationship lifecycle and all exports/reporting/finance workflows.
- Route-wide policy integration with documented grant/action/scope parity. The policy model currently lacks an obvious safe mapping for all legacy assignment/submission actions.
- Institution-less legacy resource classification and migration plan.
- File object ownership beyond route authorization (including storage metadata and signed URL lifecycle).
- Background tenant propagation; `apps/api/app/workers` is empty.
- Full two-institution CRUD/export/download coverage across all resource families.
- Runtime regressions, full backend suite, compile, frontend checks/build, and production infrastructure verification.

No claim of route-wide tenant isolation, full policy enforcement, complete MFA, or production readiness is made.
