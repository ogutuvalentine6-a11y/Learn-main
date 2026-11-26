# Implementation Roadmap (Stage B; nothing approved yet; each phase needs approval and a backup first)

Principles: additive changes, one reviewed change at a time, positive and negative tests before the next step, no
destructive database operations, no production-readiness claim without evidence.

| Phase | Objective | Reuse | New | Key tests | Approval needed |
|---|---|---|---|---|---|
| 1 Preservation | Settle the baseline; commit or archive deliberately | backups, baseline2, git | none | preservation diff | Q1 |
| 2 Quick fixes | PATCH_PROPOSALS P-1 to P-3 | existing files | none | one test per patch | per patch |
| 3 Identity | MFA required for privileged roles; encrypt TOTP secret; shorter tokens | sessions, TOTP | refresh flow | admin without MFA denied | settings in Q6 |
| 4 Authorization | authorize() dependency, shadow then enforce route families | engine, tenant helpers | decision audit | allow/deny parity per route | Q3, Q11 |
| 5 Tenant data | scopePath, indexes, institution-less rule | institutions, memberships | scopePath backfill, query_scope filters | two-institution matrix | Q2, Q4 |
| 6 Admin | scoped admins, approval for role changes and sensitive reads | audit log | grants/approvals store | no unscoped admin read or delete | Q3 |
| 7 Guardians | consent, verification, expiry, revocation record | guardian_links | consent fields | guardian without consent denied | Q5 |
| 8 Notes and tasks | review work_items against the notes rules | work_items | review fixes | owner-only personal notes | none beyond review |
| 9 Operations | structured audit, health checks, backups with restore test | log_action | monitoring, runbooks | restore drill | Q7 |
| 10 Later phases | AI controls, library moderation, analytics, Kenya/Africa configuration, accessibility | existing routers | configuration layers | per module | separate approvals |
