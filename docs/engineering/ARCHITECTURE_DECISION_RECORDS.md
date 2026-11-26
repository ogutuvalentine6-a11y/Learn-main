# Architecture Decision Records

## ADR-001: Preserve MongoDB and FastAPI

MongoDB/Motor remain the database/async backend because they match existing application models and offer the least disruptive tenant/institution implementation.

## ADR-002: Additive institutional collections

Institution nodes and memberships are additive collections. Existing records receive no destructive reassignment. Legacy courses remain valid without `institutionId`.

## ADR-003: Shadow policy engine before enforcement

The existing policy engine is integrated for evaluation but not broad enforcement. Existing authorization remains authoritative until route-level compatibility tests demonstrate safe parity.

## ADR-004: Server-side session records

New JWT logins create a hashed-independent random server-side session record. Logout, password change/reset and revoke-all can revoke sessions without breaking legacy tokens that have no `sid`.

## ADR-005: Enumeration-safe password reset

Reset requests return the same response for existing and unknown addresses. Tokens are random and only their SHA-256 hashes are stored.

## ADR-006: Preserve external service boundaries

Cloud storage, email, payment and identity integrations remain behind application services. Production success is not fabricated when credentials are absent.
