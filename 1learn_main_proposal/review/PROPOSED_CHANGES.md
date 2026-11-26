# Proposed Changes (NOTHING APPLIED; each needs explicit owner approval, backup first)

## A. Role mapping (decision needed)
| Existing | Proposed | Note |
|---|---|---|
| student | STUDENT | scope SELF + enrolments |
| staff | LECTURER or TEACHER | needs course/institution assignment before scoping |
| admin | PLATFORM_ADMIN | NOT automatically GLOBAL_SUPER_ADMIN |
| guardian | PARENT | needs consent/verification data |
| (new) | GLOBAL_SUPER_ADMIN | assigned deliberately to named people only |

## B. Small fixes to existing files (each requires per-file permission)
1. `apps/api/app/routers/search.py`: escape `q`; apply `enforce()`. (F-05, F-06)
2. `apps/api/app/routers/public_api.py`: fix certificate projection, minimise response, rate-limit public routes, add status check to instructor detail. (F-04, F-06, F-09)
3. `apps/api/app/routers/guardian.py`: replace returned temp password with one-time link / forced change; review `guardian_students` fields. (F-07, F-10)

## C. New, additive work (no existing file changes until wired)
1. Shadow-mode authorization dependency and adapters in a new module, comparing engine decisions with `require_role`.
2. New collections: institutions, campuses, departments, memberships, access_grants, notes, tasks, audit hardening; ancestor-id arrays and indexes.
3. Guardian consent fields and revocation records.
4. MFA and server-side sessions for privileged roles.
5. Migration tooling (none exists today).

## D. Order
Phase 1 preservation (done) -> Phase 2 assessment (this folder) -> B fixes (after approval) -> C1 shadow mode -> C2/C3 data model -> C4 -> enforce.

## E. Questions for the owner
1. Approve mapping admin -> PLATFORM_ADMIN? Who are the initial GLOBAL_SUPER_ADMIN accounts?
2. Keep MongoDB as the single source of truth? (assumed yes)
3. Legal basis for guardian consent and student-data access (e.g. Kenya's Data Protection Act 2019): needs qualified review.
4. Which production settings apply: `COOKIE_SECURE`, token lifetime, CORS credentials?
5. Which fixes in section B may I draft as patch files for your review?
