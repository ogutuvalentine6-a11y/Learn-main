# AWS — Free-First Resources

**Verification date:** 2026-11-23 · **Re-verify:** quarterly

## Official documentation 🟢

- AWS Documentation home — https://docs.aws.amazon.com/
- AWS Well-Architected Framework — https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
- AWS Well-Architected Labs — https://wellarchitectedlabs.com/
- AWS Architecture Center — https://aws.amazon.com/architecture/
- AWS Prescriptive Guidance — https://aws.amazon.com/prescriptive-guidance/

## Free tier 🟠 (card required to register)

- Free tier page — https://aws.amazon.com/free/
- **12-month free:** 750 h/mo t2.micro/t3.micro EC2, 5 GB S3, 750 h RDS db.t3.micro.
- **Permanently free:** 1 M Lambda requests/mo, 25 GB DynamoDB, 1 M SNS publishes.
- **Burns money fastest:** NAT Gateway (~$32/mo), unattached EBS, unattached Elastic IPs, egress.

## Cost tools 🟢

- AWS Pricing Calculator — https://calculator.aws/
- Cost Explorer (needs account) — https://aws.amazon.com/aws-cost-management/aws-cost-explorer/

## Free learning 🟡 (account required)

- AWS Skill Builder free tier — https://skillbuilder.aws/
- AWS Workshops — https://workshops.aws/
- AWS Samples on GitHub — https://github.com/aws-samples
- AWS Blogs — https://aws.amazon.com/blogs/

## Local alternatives (use these for labs)

| Cloud lab | Local equivalent |
|---|---|
| EC2 instance | Multipass / Proxmox / VirtualBox VM |
| S3 bucket | MinIO: `docker run -p 9000:9000 minio/minio` |
| RDS Postgres | `docker run postgres:16` |
| Lambda | LocalStack: `localstack/localstack` |
| DynamoDB | `amazon/dynamodb-local` |
| IAM policy testing | `iam-policy-simulator` + local JSON editor |

## Teardown checklist (run after every session)
