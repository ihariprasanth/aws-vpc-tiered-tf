# aws-vpc-tiered-tf

**Deployment Status:** `not deployed` (Terraform blueprint + static graph/CIDR verifier — zero AWS spend).

A least-privilege three-tier AWS VPC layout (`public ALB` → `private App` → `isolated Multi-AZ DB`) paired with an offline Python verifier that checks CIDR non-overlap and guarantees the database security group never allows public ingress.

## Architecture

```mermaid
flowchart LR
    Inet["Internet (443)"] --> ALB["Public Subnet · ALB SG"]
    ALB -->|"8080 from alb-sg"| App["Private Subnet · App SG"]
    App -->|"5432 from app-sg"| DB["Isolated Multi-AZ Subnets · DB SG"]
```

## Verify Locally

```bash
python -m unittest discover -s tests -v
cd infra && terraform init -backend=false && terraform validate
```

## License

MIT License — see [LICENSE](LICENSE).
