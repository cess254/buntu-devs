# Migration Plan (Hybrid Dual-Track with Hard Cutover)

## Scope and Intent

1. This migration is not a permanent compatibility program.
2. We run a short dual-track build to reduce cutover risk.
3. After Week 12 cutover, replaced legacy flows are retired.
4. PostgreSQL is the required runtime for all v2 work.

## Current vs Target Runtime

### Current (to be strangled)
1. `core`, `adminportal`, `employeeportal` own mixed view + business logic.
2. Legacy templates still execute critical mutations.

### Target (system of record at cutover)
1. Backend contract-first APIs under `/api/v1`.
2. Domain service ownership in `helpdesk/apps/*/services` (and migrated service modules in active runtime).
3. Next.js app as primary frontend.
4. Tenant isolation + RBAC + audit enforced server-side.

## Hard Rules During Migration

1. Legacy modules are adapters only for migrated domains.
2. New business logic cannot be added to legacy portal views.
3. New frontend work must call `/api/v1` only.
4. Tenant resolution must happen server-side on every request.
5. Replaced legacy routes are removed at cutover, not maintained indefinitely.

## Incremental Migration Sequence

### Step 1: Tenant Baseline
1. Backfill null tenant ownership to a default organization.
2. Enforce `organization_id` on tenant-owned entities.
3. Add tenant-leading indexes and tenant-scoped uniqueness constraints.

### Step 2: Auth and RBAC
1. Use JWT access token for API calls.
2. Rotate refresh tokens with reuse detection.
3. Keep session auth only for internal admin operations where required.
4. Enforce role/permission checks on all mutating APIs.

### Step 3: Ticket Domain Refactor
1. Route ticket operations through service layer:
   - create
   - assign
   - transition
   - comment
   - attachments
   - bulk actions.
2. Add workflow transition guards and transition history.
3. Add SLA policy binding and breach/escalation events.

### Step 4: Next.js Frontend Migration
1. Migrate core ticket surfaces first:
   - list
   - detail
   - filters
   - comments
   - bulk actions.
2. Disable template-driven mutation routes for migrated features.
3. Keep legacy templates only for untouched modules until replacement.

### Step 5: Automation and SLA Intelligence
1. Trigger-condition-action engine with versioning and run logs.
2. Async executor with retries and idempotency.
3. SLA intelligence with policy-driven reassignment and escalation.

### Step 6: Integrations and Realtime
1. Signed outbound webhooks with retries and delivery logs.
2. Slack integration and connector framework.
3. WebSocket ticket events for assignment/status/comment.

### Step 7: Cutover and Retirement
1. Shift primary traffic to Next.js + `/api/v1`.
2. Disable replaced legacy endpoints and template mutation routes.
3. Execute rollback drill and finalize decommission report.

## Data Migration Safety Controls

1. Every schema migration includes rollback notes.
2. Backfills must be idempotent and resumable.
3. Dry-run migration in staging is mandatory before production execution.
4. Cutover uses explicit route-level feature flags.

## Quality Gates

1. Tenant isolation tests on every read/write endpoint.
2. RBAC allow/deny matrix across critical domains.
3. Workflow guard and SLA timer/breach test coverage.
4. Automation retry/idempotency and webhook DLQ tests.
5. Load tests for core ticket read/write paths.
6. Security regression tests for auth, rate limiting, and permission bypass.
