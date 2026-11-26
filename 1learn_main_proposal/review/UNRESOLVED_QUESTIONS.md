# Unresolved Questions Requiring Owner Approval

1. Were the changes between 2026-11-19 09:53 and 2026-11-20 16:32 (48 changed files, about 50 new files, docs/engineering/*)
   made at your request by another tool or session? This decides which state is the baseline.
2. Is the platform intended to run for many institutions (multi-tenant) or one? This sets the severity of F-01 and T-01.
3. Should legacy admin stay global, or split into platform admins and scoped institution admins? Who are the first GLOBAL_SUPER_ADMIN accounts?
4. How should institution-less courses and records be treated: backfill to a legacy institution, or platform-staff only?
5. What is the legal basis and consent process for guardian access to student data (for example under Kenya's Data Protection Act 2019)? Needs qualified review.
6. Production settings: TRUSTED_PROXY_IPS, COOKIE_SECURE, access-token lifetime, whether MFA is mandatory for admins and staff.
7. Deployment target and Python version (the local venv is Python 3.14.7; a root vercel.json exists and was modified on 2026-11-19).
8. May the legacy apps/web/pages/api/* routes be retired later, and should a regression test pin the /api/* rewrite meanwhile?
9. Which items in review/PATCH_PROPOSALS.md may be applied, one at a time, after a backup?
10. Where should the Cloud Engineering curriculum live (docs/cloud-engineering/ was added outside this audit)?
11. Which of the three engine copies is canonical (workspace, _security_proposal, apps/api/app/policy_engine)?
