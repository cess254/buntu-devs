# SaaS Upgrade Program (Major Reset, 12 Weeks)

## Execution Model

1. Hybrid dual-track with hard cutover.
2. Build v2 in parallel while freezing non-critical legacy feature work.
3. No legacy compatibility guarantees after final cutover.
4. PostgreSQL is mandatory for all new backend work.
5. Next.js starts immediately as API-driven frontend.

## Stage 0 (Week 1): Program Reset and Environment Hardening

### Actions
1. Freeze feature work in legacy view-heavy paths except critical bug fixes.
2. Require Postgres + Redis + MinIO local stack for developers.
3. Define v2 ownership boundaries:
   - legacy modules become adapters only
   - all new business logic goes to v2 domain services.
4. Publish cutover/deprecation intent and migration governance.

### Exit Outputs
1. One v2 runtime profile (`docs/saas/V2_RUNTIME_PROFILE.md`).
2. One migration checklist (`docs/saas/MIGRATION_CHECKLIST.md`).
3. One deprecation policy (`docs/saas/DEPRECATION_POLICY.md`).

## Stage 1 (Week 2-3): Tenant and Identity Core

### Actions
1. Enforce `organization_id` on tenant-owned entities.
2. Backfill existing rows to a default organization.
3. Introduce organization, membership, team, and tenant policy services.
4. Enforce strict server-side tenant resolution.
5. Add tenant-leading composite indexes and tenant-scoped uniqueness.

### Exit Output
1. All ticket/user/client reads and writes tenant-scoped by service layer.

## Stage 2 (Week 3-4): Auth and RBAC Hardening

### Actions
1. Implement JWT access token + rotating refresh token flow for API clients.
2. Keep session auth only for internal admin operations where required.
3. Complete RBAC engine:
   - permission catalog
   - roles and role bindings
   - middleware and service checks
   - audit trail for grant/revoke events.

### Exit Output
1. Permission-enforced API mutations with tenant-safe auth claims.

## Stage 3 (Week 4-6): Ticket Domain Refactor

### Actions
1. Move ticket business operations into service layer:
   - create
   - assign
   - transition
   - comment
   - attachment
   - bulk actions.
2. Implement workflow state machine and transition guards.
3. Persist transition history.
4. Bind SLA policies, add timers, breach events, escalation hooks.

### Exit Output
1. No critical ticket business logic remains in portal views.

## Stage 4 (Week 5-7): Next.js App Start (Immediate Path)

### Actions
1. Build frontend workspace with:
   - auth-aware app shell
   - role-aware navigation
   - ticket list/detail workspace
   - comments
   - filters
   - bulk actions.
2. Consume `/api/v1` only from frontend.
3. Remove direct template-driven mutation paths for migrated features.
4. Keep legacy templates only for untouched modules during migration window.

### Exit Output
1. Production-capable SPA for core ticket operations.

## Stage 5 (Week 7-9): Automation + SLA Intelligence (Market Capture Pack)

### Actions
1. Implement rule engine (trigger -> condition -> action) with versioning and logs.
2. Add async executor with retries, idempotency keys, and dead-letter behavior.
3. Add SLA intelligence:
   - breach prediction signals
   - automatic escalation
   - policy-based reassignment.

### Exit Output
1. Admin-configurable automations and SLA dashboards with measurable outcomes.

## Stage 6 (Week 9-10): Integrations and Realtime

### Actions
1. Deliver outbound webhooks with signatures, retries, and delivery logs.
2. Deliver first integrations:
   - Slack notifications
   - webhook connector framework.
3. Enable WebSocket realtime updates for assignment/status/comment events.

### Exit Output
1. Reliable integration eventing and realtime collaboration baseline.

## Stage 7 (Week 10-11): Security, Observability, and Performance

### Actions
1. Add structured logs, metrics, tracing, and SLO dashboards.
2. Enforce production security baseline:
   - rate limits
   - lockout policy
   - secure cookies
   - CSP
   - CORS
   - secret management.
3. Optimize high-cardinality tenant queries and cache hot paths.
4. Run load-test-driven index tuning.

### Exit Output
1. Release gates tied to latency, error, and SLA metrics.

## Stage 8 (Week 12): Hard Cutover and Legacy Retirement

### Actions
1. Route primary traffic to Next.js + `/api/v1` platform.
2. Disable or retire replaced legacy endpoints and template mutation routes.
3. Finalize migration docs, incident runbooks, and rollback playbook.

### Exit Output
1. v2 is system of record and legacy path is decommissioned.

## API and Contract Baseline

1. Required `/api/v1` endpoints:
   - `POST /auth/login`
   - `POST /auth/refresh`
   - `POST /auth/logout`
   - `GET/POST/PATCH /tickets`
   - `POST /tickets/{id}/comments`
   - `POST /tickets/{id}/transition`
   - `GET/POST /automations`
   - `GET /sla/policies`
   - `GET /analytics/sla`
   - `POST /webhooks`
   - `GET /webhooks/deliveries`.
2. Access token in Authorization header.
3. Refresh token in secure httpOnly cookie with rotation and reuse detection.
4. Structured error envelope with request ID and machine-readable error codes.

## Test and Release Gates

1. Tenant isolation tests for every read/write endpoint.
2. RBAC allow/deny matrix for ticket/user/automation/billing actions.
3. Workflow transition guard tests and SLA breach/timer tests.
4. Automation idempotency/retry and webhook signature/retry/DLQ tests.
5. Realtime delivery tests for ticket changes/comments.
6. Performance tests for ticket list/detail/comment/assignment paths.
7. Security tests for token rotation, lockout/rate limit, and permission bypass.
8. Deployment gate: tests green + migration dry run + staging SLO pass + rollback verified.
