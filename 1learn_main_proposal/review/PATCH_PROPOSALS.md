# Patch Proposals (NOT APPLIED; each needs explicit owner approval and a backup)

Exact text from Step 14/15 output. Apply nothing until approved.

## P-1 policy_adapter.py: stop shadowing the engine's Role
- File: apps/api/app/core/policy_adapter.py
- Remove the line:  Role = Literal["student", "staff", "admin", "guardian"]
- Then remove the now-unused import:  from typing import Literal
- Test: unit test that evaluate_shadow_decision("u1", "staff", "course", "read", institution_id="i1") no longer returns deny_invalid_input.
  (Adapter also builds anchor and chain from the same caller input; do not wire it for enforcement as written.)

## P-2 public_api.py: instructor detail should require an active account
- File: apps/api/app/routers/public_api.py, line ~102
- Old: u = await db.users.find_one({"_id": oid, "role": "staff"}, {"password": 0})
- New: u = await db.users.find_one({"_id": oid, "role": "staff", "status": "active"}, {"password": 0})
- Test: blocked staff id returns 404.

## P-3 guardian.py: do not return exception text
- File: apps/api/app/routers/guardian.py, guardian creation
- Old: raise HTTPException(status_code=409, detail=f"Could not create: {e}")
- New: raise HTTPException(status_code=409, detail="Could not create guardian")  (log the exception server-side)

## P-4 guardian temp password (design, not a patch)
Replace the returned tempPassword with a one-time set-password link, forced change at first login, and expiry.
