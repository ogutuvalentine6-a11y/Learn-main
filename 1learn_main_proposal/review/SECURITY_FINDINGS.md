# Security Findings (Stage A, provisional)

Severity is provisional until each item is verified. Nothing below was exploited or executed.
Status: CONFIRMED-BY-CODE (visible in the code read), LEAD (needs more reading), DESIGN-GAP (absent capability).

## F-01 Unscoped admin role (DESIGN-GAP, High)
- Risk: 82 routes accept `admin` with no scope; any admin is platform-wide. No separation of duties or time-limited elevation.
- Scenario: a compromised or malicious admin account reads or changes everything.
- Mitigation: map `admin` to PLATFORM_ADMIN, add scoped roles, named GLOBAL_SUPER_ADMIN, approvals for sensitive data.
- Test: `test_global_admin.py`, `test_tenant_isolation.py` (engine); integration tests once wired.

## F-02 No tenant isolation (DESIGN-GAP, High for multi-institution use)
- Risk: no institution fields exist; every staff/admin query is global. Cross-institution exposure is guaranteed once institutions are added.
- Mitigation: add hierarchy collections and ancestor arrays; filter inside queries via `query_scope`.
- Test: cross-tenant list/read/search tests.

## F-03 No MFA, no session revocation, multi-day JWT (DESIGN-GAP, High for admin accounts)
- Risk: a stolen cookie or password gives full admin access until expiry. No way to revoke a session.
- Mitigation: MFA for privileged roles, server-side session ids with revocation, shorter access tokens plus refresh.
- Test: login/MFA/revocation tests.

## F-04 Certificate verification likely fails and over-discloses (CONFIRMED-BY-CODE, needs a test)
- Component: `public_api.py` `certificate_verify`.
- Issue 1: `find_one(..., {"password": 0, "fullName": 1, "email": 1})` mixes exclusion and inclusion, which MongoDB rejects, so valid certificates probably return 500. Not run.
- Issue 2: public response includes the student's full name and the internal `emailSent` flag. Whether certificate ids are unguessable is UNKNOWN.
- Mitigation: inclusion-only projection; return minimal fields (valid, course, issue date, maybe masked name); ensure ids are random.
- Test: verify valid, invalid and malformed ids; enumeration/rate-limit test.

## F-05 Unescaped regex in public search (CONFIRMED-BY-CODE, Medium)
- Component: `search.py`: user input `q` goes directly into `$regex` across 5 collections, unauthenticated.
- Risk: regex injection and CPU-heavy patterns; no rate limit.
- Mitigation: `re.escape(q)` or a text index; apply `enforce()`.
- Test: pathological pattern returns quickly; 429 after threshold.
- Note: result filtering is sound (active/approved/published only; instructors expose name and field only).

## F-06 Public endpoints without rate limiting (CONFIRMED-BY-CODE, Medium)
- Components: `search.py`, `public_api.py` (5 routes), `public.py`. `enforce()` is used only in auth, uploads and four routers' write routes.
- Mitigation: apply the existing limiter to public routes. Check the limiter's implementation (per-process vs shared) first.

## F-07 Guardian temporary password returned in API response (CONFIRMED-BY-CODE, Medium)
- Component: `guardian.py` returns `tempPassword`. No must-change-on-first-login flag found in this file. Generation method UNKNOWN (value hidden by redaction).
- Risk: plaintext credential in responses, logs and proxies; account stays usable with it.
- Mitigation: one-time set-password link, forced change, expiry; confirm CSPRNG generation.

## F-08 Guardian links lack consent, verification, expiry, history (DESIGN-GAP, Medium)
- Component: `guardian_links` (guardianId, studentId, relationship, linkedBy, linkedAt). Delete is a hard delete.
- Risk: no evidence of legal authority or consent; no revocation trail. The engine denies parents without consent, which is safe but blocks the feature.
- Mitigation: add consent/verification/expiry fields and a revocation record. Legal requirements need owner and legal review.

## F-09 Public instructor detail skips status check (CONFIRMED-BY-CODE, Low)
- `instructor_detail` queries `role: staff` without `status: active`, unlike search. Blocked staff may remain publicly visible. Also exposes school and location.

## F-10 Guardian student listing may over-expose (LEAD, Medium)
- `guardian_students` fetches the student with exclusion projection `{"password": 0}`, which returns every other field. Whether the response filters fields is UNKNOWN.

## F-11 Audit logging coverage and integrity (LEAD)
- `log_action` records actor, action, target, meta. UNKNOWN: IP/device, append-only protection, whether reads, denials and admin.py actions are logged, retention.

## F-12 Cookie auth and CSRF (LEAD)
- SameSite=lax cookie with state-changing endpoints. UNKNOWN: CSRF defences, `allow_credentials`, production `COOKIE_SECURE`.

## F-13 Routers with fewer auth dependencies than routes (LEAD)
- academic 13/8, modules 8/5, jobs 7/5, resources 7/5, timetable 7/5, reels 9/7, admissions 6/4, courses 4/3, learning 6/5, payments 3/2, homepage 3/2, gamification 2/1.
- Many are probably intentionally public (list/read). Needs per-route review. The counting method can miss differently named dependencies.
