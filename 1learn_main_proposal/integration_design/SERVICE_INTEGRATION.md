# Service integration order (not applied)

1. One canonical engine copy plus a test suite that runs against it (the workspace suite passes against the app copy).
2. Fix the small items in PATCH_PROPOSALS.md after approval, each as a reviewed change with a backup.
3. Add the `authorize` dependency and shadow-compare on the quiz and resource routes already gated.
4. Add tenant scopePath and backfill rules, then migrate list endpoints (courses, users, logs) to query_scope.
5. Move admin routes to scoped roles with approval for role changes and sensitive reads.
6. Guardian consent model, then enable the PARENT path.
7. Require MFA for privileged roles; encrypt TOTP secrets; shorten token life.
Each step needs two-institution positive and negative tests before the next begins.
