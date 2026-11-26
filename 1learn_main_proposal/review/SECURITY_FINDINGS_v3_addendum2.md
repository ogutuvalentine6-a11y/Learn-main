# Security Findings v3 addendum 2 (Step 16 evidence; code reading)

- N-07 raised: apps/web/pages/api/auth-login.ts inserts a session with no mfaPending/mfaVerified. FastAPI rejects only
  mfaPending == true or mfaVerified == false, so absent fields pass. Shadowed today by the beforeFiles rewrite in
  next.config.js (/api/* goes to FASTAPI_BACKEND_URL). Latent MFA bypass if the rewrite is removed. Do not delete the route
  without approval; add a regression test for the rewrite.
- N-12 MFA is opt-in per user (mfaEnabled); mfaRequired is a model field with no enforcement seen. Admins are not forced to enrol.
- N-13 mfaSecret is written to the user document (auth.py:332). Encryption at rest unverified. Response models must exclude it. Checked in Step 17.
- F-08 confirmed: guardian consent exists only in the engine; the application has no consent field.
- Engine regression: the workspace suite (85 tests) passes against apps/api/app/policy_engine. It does not test the added PLATFORM_ADMIN library-item grant.
- Policy gate callers confirmed: resources.py and quizzes.py only.
