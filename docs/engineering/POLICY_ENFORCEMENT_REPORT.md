# Policy Enforcement Report

## State

The policy engine is used in shadow mode by its adapter and is an enforcing deny gate on a limited quiz/resource route family. Legacy role and tenant checks remain authoritative elsewhere.

## Phase 4.2 verification

- 246 backend tests passed with the existing shadow policy implementation.
- No policy engine route call sites were introduced in this pass.
- Tenant/role fixes remain direct, legacy authorization-based controls until policy parity is demonstrated.

## Verified

- `app/policy_engine` is integrated and importable.
- `evaluate_shadow_decision` builds principals and target contexts.
- Institution membership and staff-course assignment checks execute independently in tenant helpers.
- Existing authorization behavior remains backward compatible.

## Discrepancies and risks

- No route-wide policy parity matrix exists yet.
- Legacy roles do not map one-to-one to every policy role: only student, lecturer/staff, platform_admin and parent mappings are defined.
- Broad enforcement is intentionally deferred until institution ownership fields exist on every tenant-owned resource.

## Phase 4.2.2 enforcement result

- `require_policy_and_course_access` now combines tenant scope and policy evaluation.
- It is enforced on course quiz detail/start and course resource create/download routes.
- A student/course delete deny-by-default test passed.
- Platform admin library create permission was added explicitly in the policy grant table.
- Route-wide enforcement remains incomplete outside these protected route families.

## Phase 3.1 verification result

- 195 routes were inventoried.
- No router call to `evaluate_shadow_decision`, `build_shadow_context`, or `record_shadow_decision` was found.
- Policy evaluation does not participate in final API authorization or database filtering.
- Route-wide policy enforcement is therefore not demonstrated.

## Incremental enforcement gate

1. Route inventory.
2. Shadow comparison with legacy `require_role` decisions.
3. Regression tests for allow/deny parity.
4. Tenant/ownership mismatch tests.
5. Enforce route-by-route with rollback to legacy checks.

## Phase 4.2.3 status

- The assignment and attendance changes apply shared tenant/course authorization while preserving their existing role, enrollment and assignment checks.
- These route families do not call the policy evaluator. The current policy model has no matching assessment-write grant for the legacy platform-admin role, and student submission actions do not map cleanly to the existing assessment grants. Enabling policy checks here without resolving those semantics would either block established authorized workflows or weaken the model.
- Payment course access and payment-provider validation are direct fail-closed checks, not policy-engine enforcement.
- Policy enforcement remains limited to quiz detail/start and course-resource create/download as previously recorded. No global mode change was made.
- Runtime regressions for this phase were not run because the test fixture destructively resets `learn_test`, which is prohibited for this task.

## Phase 4.2.4 current status

- The test harness now uses a fresh, unique, verified-local test database and does not drop databases. The full backend suite passed: 257 passed in 187.96 seconds.
- Policy evaluation remains limited to the quiz and course-resource operations described above. Assignment, attendance, payment, guardian, finance, analytics, notifications, and learning checks added or exercised in this phase are direct authorization checks; they are not evidence of policy-engine enforcement.
- A complete inventory of 197 runtime HTTP operations is available in [PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md](./PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md). Its declared-auth labels do not imply policy invocation.
- No global policy-enforcement mode change was made. Route-wide policy integration remains incomplete pending action/role/scope parity and route-specific allow/deny regressions.

The old test-fixture limitation above is historical and is superseded by the isolated-database verification in the [Phase 4.2.4 execution report](./PHASE_4_2_4_EXECUTION_REPORT.md).
