# Enterprise Monitoring & Observability

## Overview

This module implements an enterprise SRE monitoring framework using Python automation, Google Cloud Monitoring, Cloud Logging integration, and Terraform-based alerting.

## Objectives

- Automate application metrics collection.
- Implement threshold-based incident detection.
- Build centralized observability dashboards.
- Automate alerting infrastructure using Terraform.
- Simulate application failures and validate incident detection.

## Architecture

Python Metrics Collector → Cloud Monitoring → Observability Dashboard → Alerting Policies → Incident Management

## Technologies

- Google Cloud Monitoring
- Google Cloud Logging
- Python
- Terraform
- GitHub

## Monitoring Metrics

| Metric | Warning | Critical |
|---|---|---|
| CPU Utilization | 70% | 90% |
| Memory Utilization | 75% | 90% |
| Application Latency | 500 ms | 1,000 ms |
| Error Rate | 2% | 5% |
| Request Throughput | Baseline dependent | Baseline dependent |

## Implementation Achievements

- Developed Python-based simulated application metrics collection.
- Implemented automated threshold evaluation.
- Published five custom metrics to Google Cloud Monitoring.
- Created custom application observability dashboards.
- Configured eight monitoring alert policies.
- Automated seven alert policies using Terraform.
- Validated Terraform infrastructure idempotency.
- Successfully triggered a Cloud Monitoring incident through simulated CPU saturation.
- Troubleshot and resolved Application Default Credentials authentication failures.

## Validation Status

- Custom metric ingestion: Verified
- Dashboard visualization: Verified
- Terraform deployment: Verified
- CPU incident detection: Verified
- Cloud Logging integration: Validation pending
- Email notification delivery: Validation pending
- Full incident recovery: Validation pending

## Environment

This implementation uses simulated application metrics and real Google Cloud monitoring infrastructure. It is designed for hands-on SRE learning and incident simulation without requiring a continuously running Kubernetes cluster.
