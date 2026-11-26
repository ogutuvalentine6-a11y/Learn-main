# Cloud Engineering — Free Resource Index

**Verification status:** URLs authored 2026-11-23. **Re-verify quarterly.**
**Free-first rule:** Prefer sources requiring no account, no payment card, no paid tier.
**Legend:** 🟢 no account · 🟡 free account · 🟠 payment card required · 🔴 paid (excluded)

| Category | File | Modules served |
|---|---|---|
| AWS | [aws.md](aws.md) | M5, M6, M7, M15, M18 |
| Azure | [azure.md](azure.md) | M5, M6 |
| GCP | [gcp.md](gcp.md) | M5, M6, M23 |
| Linux | [linux.md](linux.md) | M2, M4, M22 |
| Networking | [networking.md](networking.md) | M3, M12 |
| Kubernetes | [kubernetes.md](kubernetes.md) | M10, M11, M16 |
| Terraform/OpenTofu | [terraform-opentofu.md](terraform-opentofu.md) | M7, M8, M20, M22 |
| Security | [security.md](security.md) | M12, M13 |
| Observability | [observability.md](observability.md) | M17 |
| SRE | [sre.md](sre.md) | M16, M19 |
| Certification | [certification.md](certification.md) | M24 |

## How to use this index

1. Read the category file matching your current module.
2. Do every lab locally first. Cloud-provider resources are for confirmation, not learning.
3. Before creating any cloud resource: read the teardown checklist in that provider's file.
4. Report dead links in a PR with the `verified_date` updated.

## Standing warnings

- **Free tiers change without notice.** A resource marked 🟡 today may require a card next quarter.
- **Card-on-file risk.** AWS, Azure, and GCP all accept a card at signup. Disable auto-upgrade; set billing alarms at $1 before creating any resource.
- **Do not leave a free-tier resource running.** The #1 cause of unexpected bills is a forgotten GPU or NAT gateway.
