# Feature Completeness Matrix (code reading and file listings; nothing was executed)

Statuses follow the directive: Existing and working (EW), Existing but incomplete (EI), Existing but disconnected (ED),
Existing but insecure (EX), Planned/Missing (M), Requires review (RR), Requires approval (RA).
"Not verified" means the audit did not run or fully read it. Test counts quoted by docs/engineering/* are their claims.

| Area | Status | Evidence / note |
|---|---|---|
| Password login, bcrypt, httponly cookie | EI, not verified | security.py, auth.py; COOKIE_SECURE default False |
| Server-side sessions, revocation, expiry | EI | dependencies.py reads auth_sessions; token life 7 days |
| TOTP MFA | EI | opt-in; secret stored in user document; enforcement for privileged roles not seen |
| Password reset | RR | web pages exist; backend routes not read |
| Flat roles (student, staff, admin, guardian) | EW (limited) | require_role; admin global |
| Policy engine | EI, ED | enforcing on quiz and resource route families only; adapter dead and buggy |
| Institution hierarchy and memberships | EI | institutions, institution_memberships, ancestorIds; institution-less courses skip checks |
| Admin scoping and approvals | EX / M | admin.py unscoped by compatibility; no approval or elevation store |
| Permission Intelligence | M | not found |
| Notes and tasks | RR | work_items model, router and page exist; not reviewed |
| Workflow automation, approvals | M | not found |
| Guardian links and parent portal | EI | links exist; no consent/verification/expiry in the app |
| Search | EW (public only) | filtered, escaped, rate limited; no permission-aware admin search |
| Digital library / resources | EI, RR | resources router gated by policy on create/download; moderation workflow not reviewed |
| Courses, modules, quizzes, assignments, attendance, timetable | RR | routers exist; tenant checks vary by router |
| Payments | RR | routers exist; this audit did not review payment code |
| Audit logging | EI | log_action exists; swallows failures; denials and engine decisions not logged |
| Rate limiting | EI | present; trusted-proxy list empty by default |
| AI services | RR | feature scaffolds reported empty by docs/engineering; not inspected |
| Analytics and reports | RR | analytics router exists; not reviewed |
| Observability | M | infra/monitoring held only .gitkeep when inspected |
| Backups, restore tests, migrations, CI/CD | M | empty migrations folder; infra subfolders reported empty |
| Frontend consistency | RR | Next.js pages router; legacy API routes shadowed by rewrite (N-07) |
| Automated tests | EI | apps/api/tests exists; workspace suite adds 85 engine tests that pass against the live engine copy |
| Kenya/Africa readiness | M / RR | country, language and curriculum configuration not reviewed |
| Accessibility, performance | RR | not assessed |
