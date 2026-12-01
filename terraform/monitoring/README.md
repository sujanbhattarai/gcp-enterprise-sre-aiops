# Terraform Monitoring Infrastructure

## Overview

Automated deployment of Google Cloud Monitoring alerting policies using Infrastructure as Code.

## Features

- Dynamic resource creation using Terraform for_each.
- Warning and critical alert thresholds.
- Custom metric-based alerting.
- Resource labels and governance.
- Repeatable infrastructure deployment.
- Infrastructure state validation and idempotency.

## Deployment Commands

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform state list
```

## Deployment Results

- Seven Terraform-managed alerting policies deployed.
- One additional CPU warning policy created manually.
- Eight total monitoring alert policies.
- Infrastructure consistency verified with zero changes during subsequent Terraform execution.

## Security

Terraform state files, saved execution plans, credentials, and sensitive variable files must not be committed to GitHub.
