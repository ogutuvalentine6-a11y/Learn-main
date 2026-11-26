# Remaining Implementation Gaps

## Phase 3 remaining critical gaps

- Institutional tenant helper exists but has not been wired into every course/assignment/submission/library/report route.
- Policy engine remains shadow-only and lacks a complete legacy/policy parity matrix.
- MFA backend exists, but frontend enrollment/verification/recovery UI is incomplete.
- External email and MFA activation require verified credentials/device workflows.

## Critical

1. Apply institutional tenant filters to every tenant-sensitive API and database query.
2. Incrementally enforce policy-engine decisions after compatibility comparison.
3. Implement MFA enrollment, login challenge and account recovery.
4. Add server-side session listing and per-device revocation UI.

## High

1. Add guardian consent/verification fields and revocation.
2. Strengthen audit events for denial decisions and sensitive reads.
3. Implement institutional membership administration UI.
4. Complete password delivery in production using verified Resend configuration.
5. Complete API input and file-upload regression coverage.

## Operations

1. Add CI workflows for backend, frontend and security tests.
2. Configure OpenTelemetry logs, metrics and traces.
3. Test MongoDB backup and restore in an isolated environment.
4. Configure Redis and deployment trusted-proxy values.

## External

1. Enterprise identity providers.
2. AI provider abstraction.
3. SMS and identity-verification providers.
4. LTI, Moodle, SCORM, xAPI and enterprise webhooks.
