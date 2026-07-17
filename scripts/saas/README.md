# SaaS Scripts

1. `bootstrap-local.ps1` starts local PostgreSQL, Redis, MinIO, Prometheus, and Grafana.
2. `open-dev-terminals.ps1` opens separate terminals for infra, Django, Next.js, and Celery.

Usage:

`powershell -ExecutionPolicy Bypass -File scripts/saas/bootstrap-local.ps1`

`powershell -ExecutionPolicy Bypass -File scripts/saas/open-dev-terminals.ps1`
