# Security Findings v2 (supersedes statuses in SECURITY_FINDINGS.md; Stage A, provisional)

Evidence: Steps 1-10 terminal output. Nothing executed against the application. Original files are unchanged.
Labels: CONFIRMED-BY-CODE, LEAD (needs more reading), DESIGN-GAP (capability absent).

## Corrections to earlier documents
- "No audit logging" was wrong: `services/logger.py` `log_action` exists (see F-11).
- `require_role` counts: admin 82 routes (47 admin-only), staff 37, student 21, guardian 2.
- 185 deleted legacy files, not 184: git quotes paths with spaces and an earlier grep missed one
  (`pexels-yankrukov-8617888 (1).jpg`). All 185 have identical copies elsewhere.
- Search results are filtered to public content (design note only); the real issues are F-05/F-06.
- Odd spacing in pasted output (e.g. `ifcourse`) is treated as a terminal artifact, not a code finding.

## Revised findings
### F-04 Certificate verification (revised)
- CONFIRMED-BY-CODE: projection mixes exclusion and inclusion (`{"password":0,"fullName":1,"email":1}`), which MongoDB rejects; probable 500 on every valid certificate. NOT executed; needs a test.
- IDs are `CERT-<year>-` + 8 hex chars (32 bits, from `secrets`). Guessable at scale without rate limiting. Severity Low-Medium.
- Public response exposes full student name and the internal `emailSent` flag.
- Mitigation: inclusion-only projection; minimal response (valid, course title, issue date, masked name); longer random ids for new certificates; rate limit.

### F-07 Guardian temporary password (revised, Low-Medium)
- Generated with `secrets.token_urlsafe` (acceptable). Residual: returned in the API response; no forced-change flag seen in guardian.py.
- Mitigation: one-time set-password link or forced change on first login; expiry.

### F-10 Guardian student list (revised, Low-Medium)
- Response is filtered to fixed fields, but includes the student's `idNumber` and `email`. No consent check (see F-08). A link check helper exists for the read-only student view.
- Decision for owner: is exposing idNumber/email to guardians necessary?

### F-11 Audit logging (revised, Medium)
- Exists: actor, action, target, meta, timestamps; used by 13+ routers; admin.py logs user update/delete, one create route, marks edit, payment verify.
- Weaknesses: write failures are swallowed (audit records can be lost silently); no IP, device, outcome, tenant or policy-decision fields; documents carry `updatedAt` and no append-only protection; reads of user data (`admin-users`) and of the log itself (`admin-logs`) are not logged; denied attempts are not logged.
- Mitigation: structured, append-only audit events including decision code, IP, request id; fail-visible alerting; log sensitive reads.

### F-12 Cookie / CORS / CSRF (revised, Low)
- `COOKIE_SECURE` defaults False but a production validator raises if it is false. CORS origins are explicit (not `*`) with credentials; `localhost:3000` remains in the production list; methods and headers are `*`. SameSite=lax mitigates most cross-site POSTs. Whether any state-changing GET exists: UNKNOWN.
- Mitigation: environment-specific origin list; explicit methods/headers; CSRF review.

## New findings
### F-14 Client IP taken from X-Forwarded-For without trust check (CONFIRMED-BY-CODE, Medium-High)
- `get_client_ip` uses the first `X-Forwarded-For` value unconditionally. If the app is reachable directly, or the proxy appends rather than replaces the header, a client can rotate the value and evade per-IP limits, including the 5/min auth limit.
- Mitigation: trust forwarded headers only from known proxies (e.g. uvicorn forwarded-allow-ips) and take the proxy-added hop. Test: spoofed header does not reset the counter.

### F-15 Rate limiter weaknesses (CONFIRMED-BY-CODE, Low-Medium)
- Limits are per IP only (no per-account throttle seen). Without `REDIS_URL`, or if Redis errors, it silently falls back to a per-process memory window, which weakens limits across workers. Rejected requests still count toward the window. Part of the file was not yet read (the `enforce` function and bucket mapping).

### F-16 Observability and security documentation absent (CONFIRMED)
- `infra/monitoring` and `docs/security` contain only `.gitkeep`.

## Positive findings (CONFIRMED-BY-CODE)
- Role is reloaded from the DB per request (not trusted from the token); bcrypt at 12 rounds; httponly cookie; production validator for COOKIE_SECURE; CSPRNG for temp passwords and certificate ids; blocked users rejected; public search is filtered to public content.

## Integration finding
- `staffassignments` (staffId, courseId, assignedBy, assignedAt) can seed COURSE-level scope anchors for LECTURER/TEACHER. Whether routes enforce it for ownership: UNKNOWN (3 usages seen).

## Still open
ACCESS_TOKEN_EXPIRE_DAYS value; `enforce()` and bucket limits; login lockout/verification checks; use of `staffassignments` in routes; `docs/architecture/REPO_AUDIT.md` (existing owner audit, not yet read).
