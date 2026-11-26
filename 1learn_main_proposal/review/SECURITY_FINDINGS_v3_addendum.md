# Security Findings v3 addendum (Step 15 evidence; code reading, nothing executed against the app)

## Changes to v3
- N-01 adapter bug confirmed in isolation (calling a typing.Literal raises TypeError), but no router calls the adapter: LOW, dead code.
- N-03 corrected: the membership-role check exists in `require_course_access`. Still open: institution-less courses skip the
  tenant check and the policy gate; 404 vs 403 reveals institution existence; list/detail ancestor handling may differ.
- N-04: the `grants.py` difference is PLATFORM_ADMIN library CRUD, consistent with global legacy admin and documented in
  POLICY_ENFORCEMENT_REPORT; remaining issue is three engine copies. LOW.
- N-06: every claim in docs/engineering checked so far matched the code; test-pass counts remain their claims.

## New
- N-07 The Next.js app has its own login route (apps/web/pages/api/auth-login.ts) with its own rate limiter that writes sessions
  directly to MongoDB: a second auth path. Reachability depends on next.config.js rewrites. UNVERIFIED.
- N-08 TRUSTED_PROXY_IPS defaults to empty: behind a proxy all clients share one rate-limit bucket (self-lockout, not bypass).
- N-09 guardian creation returns raw exception text on failure (`Could not create: {e}`), admin-only route. LOW.
- N-10 tenant.py maps any enabled MFA to MFA.HARDWARE and always uses Sensitivity.INTERNAL, so engine MFA/sensitivity rules are inert there.
- N-11 The engine's scope gate passes by construction in `require_policy_and_course_access` (anchors equal the target chain).

## Still open from earlier
F-01 (admin global by compatibility), F-07 (temp password returned), F-08 (no consent/verification/expiry on guardian links),
F-09 (instructor detail without status filter), F-13 (route-by-route auth coverage unverified).
