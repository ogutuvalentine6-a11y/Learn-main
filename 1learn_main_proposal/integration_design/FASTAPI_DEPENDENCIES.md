# FastAPI integration design (not applied)

1. Keep get_current_user (cookie/bearer, sid, revocation, MFA-pending). It is the authentication layer.
2. Add one new dependency, `authorize(resource, action, scope_resolver)`, in a NEW module:
   - build Principal from the session and memberships (never from request fields; account_verified from the user record);
   - call scope_resolver(request, db) to get a TargetContext whose chain comes from the database;
   - call evaluate(); on deny, raise 404 when decision.conceal_existence else 403;
   - always record the Decision (code, policy version, grant id) through the audit layer.
3. Shadow phase: run `authorize` beside require_role on a route family, log disagreements, enforce nothing.
4. Enforcement phase: switch one route family at a time after zero unexplained disagreements and passing allow/deny tests.
5. Do not use policy_adapter.py as written (Role shadowing, anchor and chain from the same input).
