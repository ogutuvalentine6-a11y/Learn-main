# Security Findings v3 (current code, read-only; Stage A)

Evidence: Step 14 output on the working tree as of 2026-11-23, after changes made between 2026-11-19 09:53 and
2026-11-20 16:32 (file mtimes). Status words: FIXED-IN-CODE / PARTLY / OPEN / UNVERIFIED. "Fixed" means the code
now does it; nothing was executed or tested by this audit. Earlier findings documents describe the 09:06 Nov 19 state.

## Preservation record
- Baseline 1 (Step 2, 930 files). By Step 13, 48 baseline files had changed and ~50 files were added in apps/, docs/
  and root. None were made by commands in this audit; the Step 11b check at 09:06 on Nov 19 was clean. A
  second proposal folder (learn_main_proposal/) and docs/engineering/* indicate another session worked in the repo.
- Backup of the current state: ~/Learn-main-backup-20261123-110630.tar.gz (347 MB, 3866 entries, videos/ excluded).
- Baseline 2 (Step 14, 977 files): 1learn_main_proposal/baseline2/. Original file contents before the changes were
  not backed up and cannot be restored from git (apps/ was untracked). HEAD unchanged: e02e9b0; nothing committed.
- The workspace is now named 1learn_main_proposal (planned name: _claude_learn_main_proposal). Not renamed back.

## Status of earlier findings
| ID | Status | Evidence |
|---|---|---|
| F-01 unscoped admin | OPEN | admin.py: require_role("admin"), users.find({}), delete_one; no institution/policy match |
| F-02 no tenancy | PARTLY | institutions, memberships, ancestorIds, tenant.py used by resources/quizzes; gaps in N-03 |
| F-03 sessions/MFA | PARTLY (large) | sid, auth_sessions revoke/expire, mfaPending/mfaVerified, TOTP; token life 7 days; MFA-required roles, secret storage, lockout UNVERIFIED |
| F-04 certificate verify | PARTLY | inclusion-only projection, emailSent removed, rate limited; student name still public; id entropy unverified |
| F-05 regex search | FIXED-IN-CODE | re.escape(q) |
| F-06 public rate limits | PARTLY | search and certificate verify call enforce; other public_api routes show none |
| F-07 guardian temp password | OPEN | tempPassword still returned; CSPRNG generation confirmed earlier |
| F-08 guardian consent model | UNVERIFIED | guardian.py/model changed; not re-read |
| F-09 instructor detail status | OPEN | no status filter at public_api.py:102 |
| F-10 guardian student list | UNVERIFIED | not re-read |
| F-11 audit logging | PARTLY | admin list reads now logged; failure swallowing and field coverage not re-checked |
| F-12 cookie/CORS | UNCHANGED | COOKIE_SECURE default False (prod validator seen earlier) |
| F-13 route auth coverage | UNVERIFIED | docs/engineering/PHASE_4_2_4_ROUTE_AUTH_INVENTORY.md is a claim, not checked |
| F-14 X-Forwarded-For | FIXED-IN-CODE | trusted-proxy list; empty list means shared proxy IP behind a proxy |
| F-15 rate limiter design | UNVERIFIED | file changed; not re-read |
| F-16 monitoring/security docs | UNVERIFIED | not re-checked |

## New findings
- N-01 policy_adapter.py shadows the engine's Role with a typing.Literal, so Role(...) raises TypeError and every
  shadow decision is deny_invalid_input (by code reading; Step 15 checks the behaviour in isolation). Logged disagreements carry no signal.
- N-02 evaluate_shadow_decision derives the principal anchor and the target chain from the same caller-supplied
  institution_id, sets chain_verified=True from its presence, and hard-codes account_active/verified=True. Contradicts the
  engine contract (chains from the DB only). Unsafe if ever used for enforcement.
- N-03 tenant.py: courses without institutionId skip the institution check; 404 vs 403 reveals whether an institution
  id exists; require_user_institution_access does not check membership role. Lines 100-272 not yet read.
- N-04 Engine copies: workspace, _security_proposal (older) and apps/api/app/policy_engine. The app copy adds full
  LIBRARY_ITEM CRUD to a role (likely PLATFORM_ADMIN, unconfirmed). Need one canonical copy and tests that cover the live one.
- N-05 Lead: user documents likely hold TOTP secrets; handlers using {"password": 0} projections must filter response fields.
- N-06 docs/engineering/*.md are unverified claims by another session; treat as hypotheses.

## Next verification
Read tenant.py 100-272, the engine-vs-app grants context, web auth routes, guardian.py consent code, and the engineering reports.
