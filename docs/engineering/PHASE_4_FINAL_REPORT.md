# Phase 4 Final Engineering Report

## Executive status

Phase 4 established the repository source of truth and completed a verified MFA frontend/backend unit plus startup/deployment corrections. It did not demonstrate route-wide tenant isolation or production readiness.

## Source of truth

- Active backend: `apps/api/app/main.py`, entered through `apps/api/main.py`.
- Active frontend: `apps/web/`.
- Deployment: corrected `vercel.json` to point web and API services at `apps/web` and `apps/api`.
- Local startup: corrected `run.sh` to start `apps/api/main:app` and `apps/web`.
- Legacy `_legacy_nextjs/` and absent `backend/app/` implementation remain preserved and are not authoritative.
- Live startup: `/health` returned `{"status":"ok"}`.
- OpenAPI: 162 paths and 196 operations, including `/health`.

## Implemented in this unit

- Added environment-variable backend URL support to Next.js rewrites.
- Added explicit development JWT fallback while production validator remains fail closed.
- Added MFA login challenge page.
- Added student security page for MFA enrollment, TOTP verification and session revocation.
- Added pending-session recovery-code login backend endpoint.
- Added recovery-code reuse test coverage.
- Corrected route inventory documentation to the authoritative backend.

## Verification

- Backend compileall: passed.
- Full backend suite: 243 passed in 169.23 seconds.
- Frontend TypeScript: passed.
- Next.js production build: passed.
- Authoritative backend health: passed.
- MFA page and student security page compiled in production build.

## Remaining acceptance gates

- Route-wide tenant enforcement across every tenant-owned resource.
- Policy engine route integration and transition to enforcement.
- Live email/MFA integration verification.
- CI/CD workflows and security/dependency checks.
- Live backup/restore demonstration.
- Multi-user load testing.
- Cloud deployment and monitoring verification.
- Full route-level object authorization matrix.

## Preservation

Existing Git work and untracked files were preserved. No commit, push, deployment, database deletion, collection drop or destructive migration was performed.
