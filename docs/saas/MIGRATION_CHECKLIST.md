# Migration Checklist (v2 Cutover Program)

## Stage 0 Readiness

1. Legacy feature freeze communicated and active.
2. Postgres/Redis/MinIO local runtime verified.
3. v2 ownership boundaries approved and published.
4. Deprecation policy approved.

## Tenant and Identity Readiness

1. Default organization bootstrap script validated.
2. Backfill run completed for tenant-owned entities.
3. `organization_id` constraints and indexes applied.
4. Tenant-scoped uniqueness constraints verified.

## Auth and RBAC Readiness

1. JWT access + rotating refresh flow enabled for `/api/v1`.
2. Refresh reuse detection tested.
3. RBAC permission checks active on mutating endpoints.
4. Grant/revoke actions recorded in audit trail.

## Ticket Domain Readiness

1. Create/assign/transition/comment operations use services.
2. Workflow transitions enforced by guard rules.
3. Transition history persisted and queryable.
4. SLA timer and breach event flow validated.

## Next.js Readiness

1. Auth-aware shell and role-aware navigation implemented.
2. Ticket list/detail/comment/bulk flows use `/api/v1`.
3. Migrated template mutation routes disabled.
4. Client-side error handling follows API error envelope.

## Automation and SLA Intelligence Readiness

1. Rule engine CRUD with versioning complete.
2. Async executor retry and idempotency validated.
3. Dead-letter handling and operational visibility in place.
4. SLA dashboard metrics verified against source data.

## Integrations and Realtime Readiness

1. Signed webhook delivery and retry logic validated.
2. Slack integration smoke test passed.
3. WebSocket updates for assignment/status/comment validated.

## Security, Observability, and Performance Readiness

1. Security controls enforced (rate limit, lockout, CSP, CORS, secure cookies).
2. Structured logs, metrics, and tracing active in staging.
3. Load test results within target SLO thresholds.
4. Query plans for tenant-heavy endpoints reviewed.

## Cutover Readiness

1. Staging migration dry run passed.
2. Rollback playbook executed successfully in rehearsal.
3. Incident runbook published and on-call ownership assigned.
4. Legacy endpoints scheduled for retirement and communicated.
5. Final go/no-go approval recorded.
