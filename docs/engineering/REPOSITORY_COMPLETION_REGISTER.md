# Repository Completion Register

| Module | Status | Evidence | Remaining work |
|---|---|---|---|
| Institutional hierarchy | Implemented/Tested/Verified | `institutions.py`, `institution.py`, 5 institution tests | Expand enforcement to every institutional resource |
| Institutional membership | Implemented/Tested/Verified | Membership create/revoke APIs and audit logs | UI for membership assignment/revoke |
| Course tenant scope | Implemented/Tested/Verified | `institutionId` validation and course model | Backward-compatible assignment for legacy courses |
| Policy engine | Shadow integrated/Tested | `app/policy_engine`, shadow evaluation adapter | Route-by-route compatibility then enforcement |
| Protected learning sessions | Implemented/Tested/Verified | Paid-enrollment/staff-assignment checks | Tenant-aware institutional course queries |
| Student upload submissions | Implemented/Tested/Verified | Enrollment and Cloudinary URL checks | Restrict URL to signed folder beyond host validation |
| Staff material uploads | Implemented/Tested/Verified | Course/session/assignment validation | Cloudinary folder claim validation |
| Password change/reset | Implemented/Tested/Verified | Auth APIs and 10 auth tests | Verified production email delivery and MFA |
| Server-side sessions | Implemented/Tested/Verified | `auth_sessions`, logout and revoke-all | Session listing/device UI |
| Notes/tasks | Implemented/Tested/Verified | APIs and frontend from previous phase | Edit/archive/delete UI and pagination |
| Phase 3.1 route inventory | Implemented/Tested/Verified | 195 routes inventoried | Route-wide tenant/policy matrix incomplete |
| Phase 4 backend source of truth | Verified | `apps/api/app` authoritative; startup and OpenAPI verified | Cloud/deployment live verification remains blocked |
| Phase 4 MFA frontend | Implemented/Tested/Verified | `/mfa`, `/student/security` production build | External authenticator verification and live email delivery |
| External integrations | Blocked | Existing config boundaries | Credentials/contracts for email, AI and identity providers |
| Production infrastructure | Blocked | Deployment and monitoring config absent | CI, OpenTelemetry, backup/restore approval |
