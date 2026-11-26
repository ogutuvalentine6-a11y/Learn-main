# P-2 status (instructor detail requires an active account)

- Proposed in PATCH_PROPOSALS.md (P-2). Backup taken 2026-11-23 11:06 (archive) and 2026-11-24 08:41 (single files in ~/learn-main-p2-backup-20261124-0841/).
- Observed 2026-11-24: apps/api/app/routers/public_api.py (modified 2026-11-23 12:01) already filters instructor detail
  with {"_id": oid, "role": "staff", "status": "active"}, identical to the proposed edit. The list endpoint already filtered by status.
- apps/api/tests/test_public_api.py was created 2026-11-23 12:08. This audit did not make either change.
- Not yet verified: that the test covers the blocked and active cases, and that it passes. No application test has been run by this audit.
