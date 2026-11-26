# Remaining Engineering Gaps

## Current status — Phase 4.2.4

Phase 4.2.4 adds targeted authorization and tenant checks and verifies the test harness against a fresh isolated database. The focused suite passed (89 tests); the full backend suite passed (257 tests); frontend typecheck and production build passed. It is not a route-wide tenant-isolation or security-completion milestone. See the [execution report](./PHASE_4_2_4_EXECUTION_REPORT.md).

## Release-blocking security work

- Complete the route-to-resource/query authorization matrix for all 197 runtime operations. The [current inventory](./PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md) reconciles the runtime/OpenAPI count and records method, path, handler and declared dependency classification, not verified per-operation tenant filters.
- Apply exact institution, ownership and relationship constraints to every sensitive query, mutation, aggregation, export, download and background operation.
- Complete role-specific cross-institution coverage for students, staff, institution administrators, guardians and platform administrators, including membership revocation, suspended users and expired sessions.
- Resolve ownership and lifecycle rules for institution-less legacy records. Compatibility access is not a permanent authorization exception.
- Integrate the policy engine route-by-route only after role/action/scope parity is documented and allow/deny regressions establish compatibility. Policy remains enforced only on a limited quiz/resource family.
- Audit guardian links and student details, finance administration, analytics/exports, file uploads/storage, notifications, and all asynchronous processing.
- Add tenant context to background jobs and ensure no job trusts client-supplied tenant identifiers. The active `apps/api/app/workers` directory is empty; scheduled/worker execution was not demonstrated.
- Verify payment transactions against provider reference, amount, currency and persisted owner/course on all callback paths, including concurrency and failure cases.

## Operational and quality gaps

- The current test fixture requires explicit opt-in and a fresh, uniquely named local test database and does not drop databases. The full suite passed against `learn_test_4f2a7c8d31b64905a6de9213b708cf44`; test runs still clear collections within that newly isolated database.
- Frontend/backend authorization parity and browser-level role flows remain unverified.
- Cloud upload isolation, CI/CD security checks, backups/restoration, production monitoring and load testing remain unverified.
- Live external email/payment delivery and production infrastructure behavior were not exercised.

## Empty-directory classification

Current meaningful empty areas include backend AI/integration feature scaffolds; `apps/api/app/api/v1`, `db/migrations`, `schemas`, staged `app/tests/*`, and `app/workers`; `infra/{compose,docker,k8s}`; `packages/{api-client,config,design-system,types}`; frontend public asset folders; and `data/{media,uploads}`. Some are unused architectural scaffolds and require product/architecture decisions; staged test folders are not the active test location; worker and deployment areas remain unimplemented or unverified. Archives, proposal trees, generated caches, and backups are not treated as missing runtime functionality. No empty directory was deleted or filled with a placeholder. See the execution report for classifications.

## Current verdict

**Partially complete; not production-ready.** Tests and frontend checks passed, and selected tenant boundaries have regression coverage. Route-wide query scoping, full policy enforcement, comprehensive two-institution coverage, storage/workers, backups, CI/CD, monitoring, and load testing remain unverified.
