# Threat Model (code reading only; nothing was exploited or executed)

Status: OPEN (not mitigated in code), PARTIAL, MITIGATED-IN-CODE (code does it, untested by this audit), UNVERIFIED.

| ID | Threat | Component | Status | Mitigation | Verifying test |
|---|---|---|---|---|---|
| T-01 | Privilege escalation: any admin can set role=admin on any user; legacy admin is global | admin.py, require_role | OPEN | scoped admin roles, approval for role grants, audit with decision code | admin cannot promote without approval; institution admin cannot touch another institution |
| T-02 | Broken object-level authorization on institution-less courses | tenant.py (`return {}` / `return course`) | OPEN | explicit backfill or platform-staff-only rule | user of institution A cannot open an institution-less course unless rule allows |
| T-03 | Broken function-level authorization: flat require_role, 196-197 routes, only two route families use the engine | routers/* | PARTIAL | route-by-route parity matrix, then enforcement | per-route deny test matrix |
| T-04 | Cross-tenant disclosure through unscoped list/aggregate queries | admin.py users.find({}), logs.find({}) | OPEN | query_scope-derived filters, pagination | two-institution list tests |
| T-05 | Insecure direct object reference / id probing: 404 vs 403 differ for institutions | tenant.py | OPEN | uniform 404 for out-of-scope | status codes identical for missing vs forbidden |
| T-06 | Role manipulation: role string read from DB per request | dependencies.py | MITIGATED-IN-CODE | keep; token role not trusted | token with forged role is ignored |
| T-07 | Scope manipulation / forged relationships: adapter builds anchor and chain from the same caller value | policy_adapter.py | OPEN but dead code | do not wire; build chains from DB | adapter test with mismatched institution ids |
| T-08 | Confused deputy: Next.js route inserts sessions without MFA fields; shadowed by rewrite | apps/web/pages/api/auth-login.ts, next.config.js | PARTIAL | regression test on rewrite; later retire route with approval | request to /api/auth-login reaches FastAPI |
| T-09 | Session compromise: 7-day token; MFA opt-in; admins not forced to enrol | auth.py, security.py | PARTIAL | shorter access token plus refresh, require MFA for privileged roles | admin without MFA cannot reach admin routes |
| T-10 | TOTP secret stored in the user document; leak via over-broad projections | auth.py:332, user projections | UNVERIFIED | encrypt at rest; never return secrets; response models exclude them | no API response contains mfaSecret |
| T-11 | Administrative impersonation | none present | MITIGATED (feature absent) | if built: engine impersonation grant, purpose, strong MFA, expiry | n/a |
| T-12 | Private-note disclosure | no notes module in code | n/a | engine rules exist (personal notes owner-only) | owner-only note tests exist in workspace suite |
| T-13 | Audit-log tampering or loss: log_action swallows write failures; no append-only protection; denials not logged | services/logger.py | OPEN | structured append-only events with decision code, alert on write failure | forced write failure raises an alert |
| T-14 | Excessive data access / enumeration: unpaginated admin user list | admin.py | OPEN | pagination, field allow-lists | list is capped |
| T-15 | Rate-limit evasion or self-lockout: TRUSTED_PROXY_IPS empty by default | rate_limiter.py, config.py | PARTIAL | set the proxy list per environment | spoofed header does not reset counter |
| T-16 | Guardian access without verified relationship or consent | guardian.py, guardian_links | OPEN | consent/verification/expiry fields, revocation record | guardian without consent is denied |
