# Phase 4.2.4 — Authorization, Tenant Isolation and Security Verification

## Verdict

**Partially complete; not a security-completion or production-readiness milestone.** Targeted tenant checks and a non-destructive test boundary are in place, and the backend suite and frontend checks passed. The endpoint inventory is complete for the active FastAPI application, but endpoint-by-endpoint database scoping and policy enforcement are not. No claim of route-wide tenant isolation, complete policy enforcement, complete MFA, or production readiness is made.

## Preservation and test database safety

- Branch: `redesign/mobile-first`.
- HEAD: `e02e9b071db4effe2c80773251cfe33f52ad089a`.
- The worktree was already dirty, including tracked deletions and extensive untracked application and documentation work. Those changes were preserved.
- No reset, clean, stash, commit, push, deployment, migration, production database operation, or database deletion was performed.
- `apps/api/tests/conftest.py` requires explicit `LEARN_ALLOW_ISOLATED_TEST_DB=1`, chooses a fresh `learn_test_<32 lowercase hex>` database, permits only localhost MongoDB hosts, pings the server, and refuses to proceed if that database already exists.
- The fixture does not drop databases. Per-test collection cleanup is performed only after the unique database has been verified absent, and only within that database.
- The full suite used `learn_test_4f2a7c8d31b64905a6de9213b708cf44` on local MongoDB. It was fresh before use and was not deleted.
- The guard protects the suite when this fixture is loaded; it is not proof that arbitrary tests, scripts, or separately configured test runners cannot point elsewhere.

## Endpoint inventory

- Runtime inventory: **197 HTTP operations**, including the directly registered `GET /health`; docs/OpenAPI routes are excluded.
- Reconciliation: the previous count of 196 expanded router operations omitted the direct health route. Runtime OpenAPI showed 197 operations; the regenerated source inventory now includes all 197.
- Full source-derived method, path, handler, declared dependency classification, and source location: [PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md](./PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md).
- Extracted declared dependencies: 32 operations with no auth dependency, 4 optional-session operations, 50 authenticated-session operations, and 111 `require_role(...)` operations.
- These are dependency declarations, not verified effective permissions. They do not prove tenant/object ownership, query filters, correct public-data handling, or authorization of every database operation. The complete endpoint-to-collection/tenant/query/test matrix remains unfinished.

## Implemented and exercised authorization areas

- Assignment create/list/detail/submission/delete/grading paths resolve their course and apply student enrollment or staff assignment/membership checks.
- Attendance reads and writes resolve the course; batch marking validates student membership before writes.
- Payment initiation and verification bind access and provider values to persisted payment/course/owner data.
- Upload and course-resource paths apply course membership/enrollment/assignment checks.
- Guardian-linked student records, finance student views, analytics student/staff views, notifications, and learning session/progress/quiz/review paths received additional active-membership or course-scope checks.
- Regression tests cover selected cross-institution and revoked-membership cases. This is not exhaustive CRUD coverage across all resource families.
- Policy evaluation remains limited to the previously documented quiz and course-resource paths. No global shadow-to-enforce switch was made.

## Verification results

- Focused tenant/security suite: **89 passed in 85.76 seconds**.
- Full backend suite: **257 passed in 187.96 seconds**.
- Frontend TypeScript check: `npm run typecheck` in `apps/web` — **passed**.
- Frontend production build: `npm run build` in `apps/web` — **passed**; Next.js compiled, completed lint/type validation, and generated 85 static pages.
- `git diff --check` — **passed**.
- Node emitted a `url.parse()` deprecation/security warning during npm startup; neither frontend command failed.
- External services and production infrastructure were not exercised.

## Remaining release-blocking verification and implementation

- **Endpoint authorization:** inspect the handler and every read, insert, update, delete, aggregation, export, and download for all 197 operations. The inventory labels declared dependencies only; most operations do not yet have evidence for tenant and object scope.
- **Policy engine:** policy evaluation is not connected route-wide. Route-specific grant/action/scope parity and allow/deny regressions are required before expanding enforcement.
- **Resource-family tests:** comprehensive two-institution CRUD/read/write coverage remains missing for exams/results, student/staff records, payment administration, guardian lifecycle, welfare, analytics/exports, notifications, and file/download flows.
- **Legacy data:** institution-less courses/resources and welfare records remain a compatibility concern. Classification and a non-destructive migration plan are outstanding.
- **Storage:** Cloudinary/provider behavior, stored-object ownership, signed URL expiry/revocation, and cross-institution download isolation were not independently exercised.
- **Background processing:** `apps/api/app/workers/` is empty; tenant propagation through worker/scheduled processing is not demonstrated.
- **Operational readiness:** CI/CD security gates, backup restoration, monitoring/alerting, external email/payment delivery, and realistic load tests remain unverified.
- **MFA:** endpoints and frontend screens exist, but a complete lifecycle test matrix (enrollment/re-enrollment, login challenge, expiry, recovery-code reuse, removal and session revocation) and external authenticator/device verification are not established by this phase's test summary.

## Empty-directory classification

The current recursive empty-directory scan found these active or potentially meaningful areas; no directory was deleted or filled with a placeholder:

- **Backend feature scaffolds:** `apps/api/app/ai/*` and `apps/api/app/integrations/{lti,moodle,oauth,oidc,saml,scorm,webhooks,xapi}` are empty. These require product scope/integration decisions rather than guessed implementations.
- **API/database scaffolds:** `apps/api/app/api/v1`, `apps/api/app/db/migrations`, and `apps/api/app/schemas` are empty. Current routes and models use other active locations; migration/schema adoption needs an architecture decision.
- **Tests and workers:** `apps/api/app/tests/{accessibility,e2e,integration,security,tenant_isolation,unit}` and `apps/api/app/workers` are empty. The maintained test suite is under `apps/api/tests`; worker behavior is unimplemented/unverified.
- **Infrastructure and packages:** `infra/{compose,docker,k8s}` and `packages/{api-client,config,design-system,types}` are empty. These are deployment/shared-package scaffolds, not production evidence.
- **Assets/data:** `apps/web/public/{fonts,icons,images}` and `data/{media,uploads}` are empty; asset and storage behavior was not verified by an empty-folder scan.
- Archived, proposal, backup, and scaffold directories are excluded from implementation claims. The scan is a snapshot, not proof that every empty folder should be populated.

## Current conclusion

**Partially complete.** The passing suites establish that the current tests passed under the isolated local database setup; they do not certify every route or query. Continue treating route-wide tenant isolation, route-wide policy enforcement, storage/background isolation, complete MFA verification, and production readiness as outstanding.
