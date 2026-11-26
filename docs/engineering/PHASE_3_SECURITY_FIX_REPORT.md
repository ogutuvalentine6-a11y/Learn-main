# Phase 3 Security Fix Report

## Fixed findings

| Severity | Area | Remediation | Evidence |
|---|---|---|---|
| MEDIUM | Legacy JWT session revocation | Dependencies now require `sid` and an active server-side session | Authentication test: legacy JWT denied |
| MEDIUM | Course resource publishing | Staff course creation requires active course assignment and tenant helper | `test_unassigned_staff_cannot_create_course_resource` |
| HIGH | Revoked membership tenant access | Membership revocation removes staff assignments for scoped institution courses | `test_revoked_membership_removes_staff_course_assignment` |

## Additional controls

- Session revocation checks occur in required and optional FastAPI dependencies.
- Next.js login/logout and auth-me paths now maintain server-side sessions.
- Course assignment/tenant helper is available for route adoption.
- Membership revocation removes matching course assignments.

## Remaining

- Tenant helper is not called by every course-scoped API.
- Policy engine remains shadow-only.
- MFA login challenge is present, but frontend MFA UI remains to be completed.
