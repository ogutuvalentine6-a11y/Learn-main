# Phase 3.1 Test Report

## Route inventory

- 195 FastAPI routes mechanically inventoried from `apps/api/app/routers/*.py`.
- Evidence: `/tmp/learn_phase31_routes.txt`.
- Inventory is source-derived and must be rerun after route additions.

## Test results

- Targeted auth/institution/security run: 30 passed in 32.25 seconds.
- Full backend suite: 242 passed in 227.18 seconds.
- Python compileall: passed.
- Frontend TypeScript check: passed.
- Next.js production build: passed.

## Regression coverage

- Legacy JWT without server-side session denied.
- Expired server-side session denied.
- Unassigned staff course resource denied.
- Membership revocation removes staff-course assignment.
- Sibling institution assignment remains intact after sibling membership revocation.
- MFA recovery code hash removal is verified.
- MFA login/recovery endpoints use auth/IP rate limiting.

## Not independently demonstrated

- Live Resend delivery.
- Live MFA authenticator/account setup on a real external device.
- Route-wide cross-tenant access over all 195 routes.
- Production HTTPS, trusted proxy and Redis deployment behavior.
