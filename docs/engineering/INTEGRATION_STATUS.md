# Integration Status

| Integration | Status | Implementation boundary | External requirement |
|---|---|---|---|
| MongoDB | Operational | Motor/FastAPI repositories | Local/test or deployed MongoDB |
| Cloudinary | Boundary implemented | Signed material/submission upload folders | Valid cloud credentials and folder policy |
| Paystack | Existing boundary | Payment initialization/verification | Verified production credentials |
| Resend | Optional boundary | Password and application email function | `RESEND_API_KEY` and approved sender |
| Redis | Optional boundary | Shared/distributed throttling | Redis topology |
| OpenTelemetry | Not implemented | No collector/backend | Collector/exporter configuration |
| AI providers | Not implemented | Empty provider directories preserve boundaries | Provider credentials and policy |
| SAML/OIDC/OAuth/LTI/SCORM/xAPI | Not implemented | Empty integration directories preserved | Vendor contracts and credentials |
