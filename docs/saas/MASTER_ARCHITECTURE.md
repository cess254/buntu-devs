# SaaS Master Architecture (Reset Baseline)

## 1. Program Direction

1. Hybrid dual-track build now, hard cutover at Week 12.
2. PostgreSQL is mandatory for all new backend work.
3. Next.js is the primary frontend path starting immediately.
4. `/api/v1` is the only supported contract for new UI and integrations.

## 2. Core Principles

1. Tenant isolation by default (`organization_id` on tenant-owned rows).
2. Service-layer ownership of business logic (no critical rules in views/templates).
3. RBAC and auth enforced server-side for all mutating endpoints.
4. Async-first execution for automations, integrations, and heavy processing.
5. Observability and security as release gates, not cleanup tasks.

## 3. Runtime Topology

1. Edge/CDN/WAF -> app traffic entry.
2. Django application runtime exposing `/api/v1`.
3. Next.js frontend runtime consuming `/api/v1`.
4. Data/services:
   - PostgreSQL (source of truth)
   - Redis (cache, queue broker, pub/sub)
   - MinIO or S3-compatible storage (attachments and exports)
   - Celery workers (async jobs)
   - Channels/WebSockets (realtime updates).

## 4. Target Code Boundaries

1. Legacy modules:
   - `core/`
   - `adminportal/`
   - `employeeportal/`
   act as adapters for untouched functionality only.
2. v2 domain ownership scaffold:
   - `helpdesk/apps/organizations`
   - `helpdesk/apps/users`
   - `helpdesk/apps/tickets`
   - `helpdesk/apps/comments`
   - `helpdesk/apps/automation`
   - `helpdesk/apps/integrations`
   - `helpdesk/apps/analytics`
   - `helpdesk/apps/core`.
3. Frontend v2 workspace:
   - `helpdesk/frontend`.

## 5. Tenant and Identity Model

1. `organization_id` required on tenant-owned entities.
2. Team and membership modeled as tenant-contained resources.
3. Tenant resolution based on authenticated claims + request context, never client-supplied tenant IDs for trust.
4. Composite indexes lead with `organization_id` on high-cardinality tables.

## 6. Auth and RBAC Architecture

1. API auth:
   - short-lived JWT access token in Authorization header
   - rotating refresh token in secure httpOnly cookie
   - refresh reuse detection and revocation path.
2. Session auth retained only for internal admin operations where needed.
3. RBAC components:
   - permission catalog
   - roles
   - bindings (user/team)
   - middleware and service checks
   - audit records on grant/revoke and privileged actions.

## 7. Ticket Domain Architecture

1. Service operations:
   - create
   - assign
   - transition
   - comment
   - attachment
   - bulk updates.
2. Workflow state machine with transition guards.
3. Transition history persisted for analytics/compliance.
4. SLA policy binding with timer events and escalation hooks.

## 8. Differentiator Pack (Automation + SLA Intelligence)

1. Rule engine: trigger -> condition -> action with versioning.
2. Async execution model:
   - retries
   - idempotency keys
   - dead-letter behavior.
3. SLA intelligence:
   - breach prediction signals
   - policy-based reassignment
   - automatic escalation.

## 9. Integrations and Realtime

1. Outbound webhook framework:
   - signatures
   - retries
   - delivery logs.
2. Slack notification integration as first connector.
3. WebSocket events for assignment/status/comment ticket updates.

## 10. API Surface Baseline (`/api/v1`)

1. Auth:
   - `POST /auth/login`
   - `POST /auth/refresh`
   - `POST /auth/logout`.
2. Tickets:
   - `GET/POST/PATCH /tickets`
   - `POST /tickets/{id}/comments`
   - `POST /tickets/{id}/transition`.
3. Automation and SLA:
   - `GET/POST /automations`
   - `GET /sla/policies`
   - `GET /analytics/sla`.
4. Integrations:
   - `POST /webhooks`
   - `GET /webhooks/deliveries`.
5. Error contract:
   - request ID
   - machine-readable code
   - stable envelope shape.

## 11. Security and Reliability Baseline

1. Mandatory rate limits and account lockout policy.
2. Strict CORS and CSP policy.
3. Secure cookies and secret management.
4. Structured logging, metrics, tracing, and SLO dashboards.
5. Release blocks on latency/error/SLA gate failures.

## 12. Cutover Doctrine

1. Primary traffic moves to Next.js + `/api/v1` at Stage 8.
2. Replaced legacy mutation routes are retired at cutover.
3. v2 becomes system of record; legacy is decommissioned.
