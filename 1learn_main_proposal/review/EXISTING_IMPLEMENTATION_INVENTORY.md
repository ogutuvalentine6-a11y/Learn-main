# Existing Implementation Inventory (Stage A, read-only)

Evidence: terminal output captured in Steps 1-8 (2026-11-19). Labels: CONFIRMED (seen in output),
LEAD (suggested by output, not verified), UNKNOWN (not examined). Nothing here was executed or tested.

## 1. Repository facts (CONFIRMED)
- Branch `redesign/mobile-first`, HEAD `e02e9b0`. Python 3.14.7 in `venv`.
- Backend: FastAPI in `apps/api` (31 router files, 35+ Mongo collections touched), MongoDB via `motor==3.7.1`.
- Frontend: Next.js (pages router) in `apps/web`, including `pages/api/*` routes.
- Other: `packages/{api-client,config,design-system,types}`, `infra/{ci,compose,docker,k8s,monitoring}`, `docs/`, `data/`, `videos/`, `backups/`.
- Baseline: 930 files hashed (excludes venv, .git, node_modules, build output, proposal folders).
  Preservation check 1 (Step 8): no baseline file changed, none missing, no new files, git status/branch/HEAD identical.

## 2. Working-tree state that predates this audit (CONFIRMED)
- 185 tracked `_legacy_nextjs/` files are deleted in the working tree (uncommitted).
- Every one has a byte-identical copy elsewhere: 179 in `apps/web`, 6 in `_archive/legacy_nextjs_artifacts` (see `LEGACY_MATCH.txt`).
- All 185 are also in git HEAD. No restore was performed or is needed.
- Untracked `.next*` build-cache folders exist under `_legacy_nextjs/`.

## 3. Authentication (CONFIRMED unless noted)
- JWT (HS256, python-jose) from cookie or Bearer header. Token carries id, role, email.
- User is reloaded from MongoDB on every request; role is taken from the DB, not the token. `status == "blocked"` is rejected.
- bcrypt, 12 rounds. Cookie: httponly, samesite=lax, `secure` driven by `COOKIE_SECURE` setting (production value UNKNOWN).
- Token lifetime = `ACCESS_TOKEN_EXPIRE_DAYS` days (value UNKNOWN). No refresh or revocation mechanism found.
- No MFA found (no totp/pyotp/mfa matches). Email-verification enforcement at login: UNKNOWN.
- CORS: explicit origins (`FRONTEND_URL`, localhost:3000). `allow_credentials`: UNKNOWN.

## 4. Authorization (CONFIRMED)
- Roles: `student`, `staff`, `admin`, `guardian` (single string per user, `models/user.py`).
- Check: `require_role(*roles)`, a flat membership test. No scope, ownership, or context in the dependency.
- Uses of `require_role`: admin appears in 82 routes (47 admin-only), staff in 37, student in 21, guardian in 2.
- Per-route ownership checks inside handlers: UNKNOWN (needs per-router review).

## 5. Data (CONFIRMED, with caveat)
- Collections seen via `db.<name>.<op>` pattern: users, courses, progresses, enrollments, sessions, payments, live_sessions,
  attendance, semesters, modules, timetable_slots, quiz_attempts, threads, welfare_tickets, submissions, reels, study_groups,
  quizzes, invoices, assignments, admissions, resources, replies, live_attendance, guardian_links, certificates,
  staffassignments, reel_likes, homepage_content, calendar_events, user_badges, jobs, points_events, notifications, counters.
- Caveat: the pattern undercounts (the logs collection used by `log_action` does not appear).
- No `institution_id`, `campus_id`, `department_id` or tenant field in `apps/api/app/models`. No institutions/campuses/departments collections seen.
- No migration files (`apps/api/app/db/migrations` is empty).

## 6. Feature matrix (statuses per directive Part 4.1)
| Area | Status | Evidence |
|---|---|---|
| Password hashing, login, cookie auth | Implemented, not verified | security.py, auth.py |
| DB-backed role check per request | Implemented, not verified | dependencies.py |
| Rate limiting | Partially implemented | auth(2), uploads(3), write_rate_guard in community/live/resources/reels only |
| Audit logging | Partially implemented, quality unknown | services/logger.py `log_action`, used by 13+ routers |
| MFA / session revocation / device management | Missing | no matches |
| Multi-tenant isolation | Missing | no tenant fields |
| Scoped RBAC/ABAC | Missing (flat roles only) | dependencies.py |
| Guardian links | Partial: no consent, verification, expiry, history | routers/guardian.py |
| Institution/campus/department hierarchy | Missing | no models/collections |
| Universal Notes, Tasks, Workflows | Missing (not found) | no collections/models |
| Permission Intelligence, Observability | Planned/UNKNOWN | infra/monitoring contents not inspected |
| Global search | Implemented (public content only) | routers/search.py |
| Automated tests | Present, not executed by us | apps/api/tests |
| Migrations | Missing | empty folder |
