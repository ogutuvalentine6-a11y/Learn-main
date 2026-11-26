# Repository Completion Register

Status legend: implemented, tested, verified, blocked, intentionally-empty.

| Directory / module | Original condition | Intended purpose | Missing work | Changes | Tests | Status | Remaining work |
|---|---|---|---|---|---|---|---|
| apps/api/app/core | existing | Backend shared configuration and security | Trusted proxy setting for rate limits | Added TRUSTED_PROXY_IPS and policy adapter | 223 API tests; policy tests | verified | Institutional role activation |
| apps/api/app/routers/work_items.py | missing | Universal notes/tasks | CRUD, owner/assignee isolation | Added API endpoints | test_work_items.py | verified | Institution, sharing UI and task assignment policy |
| apps/api/app/models/work_items.py | missing | Notes/tasks persistence schemas | Pydantic models | Added validated models | test_work_items.py | verified | Migration/index verification in live environment |
| apps/api/app/routers/public_api.py | incomplete | Public catalog and certificate verification | Mixed certificate projection and public exposure | Fixed projection, removed emailSent, added general rate limit | test_public_api.py | verified | 32-bit legacy certificate IDs require migration decision |
| apps/api/app/routers/search.py | incomplete | Public cross-content search | Regex escaping and rate limiting | Added re.escape and general rate limit | test_search.py | verified | Persistent search/analytics unavailable |
| apps/api/app/services/rate_limiter.py | incomplete | IP and Redis/in-memory throttling | Unconditional forwarded IP trust | Trust XFF only for configured proxy IPs | test_security.py | verified | Configure trusted proxy IPs in deployment |
| apps/api/app/core/policy_adapter.py | missing | Shadow policy-engine integration | No application adapter | Added DB-derived shadow context | test_policy_adapter.py | verified | Enforce only after institution/campus/consent data exists |
| apps/web/pages/student/work.tsx | missing | Student notes/task UI | No frontend surface | Added accessible responsive page | TypeScript and Next build | verified | Delete/edit note UI and due-date task form |
| apps/api/scripts/scripts_init_indexes.py | existing | MongoDB indexes | Missing notes/tasks indexes | Added owner/assignee indexes | compile check | implemented | Run with explicit database authorization |
| apps/api/app/ai/* | empty | Future AI provider modules | External provider/credential boundary | No production fake implementation | none | blocked | Provider credentials and architecture approval |
| apps/api/app/api/v1 | empty | Versioned API boundary | Backward compatibility not required for current proof | Preserved | none | intentionally-empty | Add after route contracts stabilize |
| apps/api/app/db/migrations | empty | Additive Mongo migrations | No schema migration needed for implemented additive collections | Preserved | none | intentionally-empty | Use isolated migration tool when a live schema change is required |
| apps/api/app/integrations/* | empty | External integrations | Credentials and data contracts unavailable | Preserved | none | blocked | LTI/Moodle/OAuth/OIDC/SAML/SCORM/xAPI/webhook credentials |
| apps/api/app/tests/{unit,integration,e2e,security,tenant_isolation,accessibility} | empty | Specialized test organization | Tests already live in apps/api/tests | Preserved; no duplicate test tree | full suite | intentionally-empty | Keep existing suite unless test taxonomy is migrated |
| apps/api/app/workers | empty | Background workers | Redis/queue infrastructure not justified | Preserved | none | blocked | Add only when scheduled work is operationally required |
| apps/web/public/{fonts,icons,images} | empty | Static assets | Existing public content elsewhere | Preserved | build | intentionally-empty | Add only licensed project assets |
| apps/web/src.scaffold.bak | existing scaffold archive | Preserve previous design work | Unknown archive, not runtime | Not modified | build/runtime ignore | intentionally-empty | Owner may reconcile later |
| infra/compose | empty | Container orchestration | Docker assets absent and live infrastructure unchanged | Preserved | none | intentionally-empty | Add after deployment topology approval |
| infra/k8s | empty | Kubernetes manifests | No evidence of need | Preserved | none | intentionally-empty | Avoid without scale/operations requirement |
| infra/monitoring | placeholder | Observability configuration | OpenTelemetry deployment config absent | Preserved | none | blocked | Provider/backend credentials and infrastructure |
| packages/* | empty | Monorepo package boundaries | Runtime does not consume package boundaries | Preserved | build | intentionally-empty | Introduce only when code extraction reduces duplication |
| data/media, data/uploads | empty | Local upload storage | Live data and object-store policy not established | Preserved | none | blocked | Choose durable object storage before production upload scale |
| videos/* | empty | Educational media assets | No approved/licensed catalog | Preserved | none | intentionally-empty | Add licensed media only |
