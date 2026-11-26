# Security Findings v3 addendum 3 (Step 17 evidence; code reading, nothing executed against the app)

- N-13 downgraded: UserPublic declares no mfaSecret and admin-users, admin-user-update and auth-me use it as response_model,
  so those routes do not return the secret. Other routes that return raw documents were not checked. Encryption of the
  stored secret at rest is unverified. Status: LOW / UNVERIFIED.
- N-10 refined: no user model seen declares mfaEnabled; tenant.py reads it with getattr(auth, "mfaEnabled", False). If extra
  fields are ignored (pydantic default) the value is always False, so MFA never reaches MFA.HARDWARE. Inference; inert today
  because sensitivity is always INTERNAL.
- Correction to the earlier inventory: a work_items model and router (NoteVisibility type, 136-line router) and a
  student/work.tsx page exist. Notes and tasks are present and unreviewed. Earlier "missing" statements are withdrawn.
- Preservation check 4 (baseline 2): no change; HEAD e02e9b0; backup gzip OK with 3866 entries.
