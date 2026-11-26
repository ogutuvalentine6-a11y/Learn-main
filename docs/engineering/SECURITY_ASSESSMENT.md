# Security Assessment

## Confirmed issues fixed

| Severity | Area | Remediation | Verification |
|---|---|---|---|
| HIGH | Public session enumeration/material URLs | Session endpoint now requires an authenticated paid student, assigned staff or admin | `test_session_list_requires_paid_student_enrollment` |
| MEDIUM | Student progress submission outside enrollment | Submission signature and record endpoints verify paid enrollment | Security tests |
| MEDIUM | Arbitrary staff material upload signatures | Material upload validates course/session and staff-course assignment | `test_unassigned_staff_cannot_sign_course_material_upload` |

## Additional controls

- Registration and login remain rate-limited.
- Password reset tokens are random, hashed at rest, short-lived and single-use.
- Password reset and password change revoke active server-side sessions.
- Logout revokes the current session.
- Reset requests use an enumeration-safe response.
- Public certificate/search hardening remains in place.
- Institution hierarchy cycles are rejected.
- Membership revocation removes institution scope.

## Phase 4.2 confirmed fixes

- Quiz list/detail operations now deny unsupported roles and scope staff to assignments.
- Assignment list/detail operations now deny guardian and unsupported roles.
- Live-session lists deny course-scoped access to unsupported roles and prefer open/general sessions only.
- Thread feeds without a course filter are restricted to general threads.

## Phase 3.1 residual risks

- Route-wide tenant isolation is not demonstrated across all 195 routes.
- Policy enforcement remains shadow-only.
- MFA backend exists without frontend enrollment/challenge/recovery screens.
- Server-side session expiry is now verified in FastAPI; Next.js login/logout has session binding, but an external browser/session matrix is not yet run.

## Residual risks

- MFA/TOTP and privileged-session elevation are not implemented.
- CSRF design is needed for browser form flows where cookies are accepted.
- Redis is optional; without shared Redis, process memory weakens distributed throttling.
- Full route-by-route tenant enforcement remains incomplete.
- Privileged role and session management need device/session UI and policy enforcement.
