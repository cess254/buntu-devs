# Final System Report (2026-03-07)

## 1) Final Architecture Diagram

```text
Next.js (helpdesk/frontend)
        |
        v
Django API (/api/v1 only for v2 mutations)
        |
        v
Domain Services (ticket_domain, tenant, rbac, automation rule engine)
        |
        v
PostgreSQL (tenant-scoped data model)
        |
        v
Redis (cache + broker + channel layer)
        |
        v
Celery Workers (automation execution + webhook delivery)
        |
        v
WebSocket Realtime (Channels ticket streams)
```

## 2) Remaining Legacy Components

1. `adminportal` templates and read workflows remain mounted for transitional read-only use.
2. `employeeportal` templates and read workflows remain mounted for transitional read-only use.
3. `core` legacy account/signup/template utilities remain for compatibility.
4. Top-level `frontend/` remains as deprecated workspace pending final deletion.

## 3) API Surface

### Auth
1. `POST /api/v1/auth/login/`
2. `POST /api/v1/auth/refresh/`
3. `POST /api/v1/auth/logout/`
4. `GET /api/v1/permissions/`

### Tickets
1. `GET|POST|PATCH /api/v1/tickets/`
2. `GET|PATCH /api/v1/tickets/{id}/`
3. `GET|POST /api/v1/tickets/{id}/comments/`
4. `POST /api/v1/tickets/{id}/transition/`

### Automation and SLA
1. `GET|POST /api/v1/automations/`
2. `GET /api/v1/sla/policies/`
3. `GET /api/v1/analytics/sla/`

### Integrations
1. `GET|POST /api/v1/webhooks/`
2. `GET /api/v1/webhooks/deliveries/`
3. `POST /api/v1/webhooks/{id}/dispatch-test/`

### Platform Ops
1. `GET /metrics/` (Prometheus).
2. `GET /api/v1/health/`.
3. `ws://.../ws/tickets/{ticket_id}/` (tenant + RBAC guarded).

## 4) Database Schema Summary

1. Tenant core: `Organization`, `Team`, `OrganizationMembership`.
2. Identity and RBAC: `User`, `PlatformPermission`, `Role`, `RolePermission`, `UserRole`.
3. Ticket domain: `Ticket`, `Comment`, `TicketTransitionHistory`, `WorkflowStatus`, `WorkflowTransition`.
4. Automation/integrations: `AutomationRule`, `AutomationExecution`, `WebhookEndpoint`, `WebhookDelivery`.
5. SLA/analytics/audit: `SLAPolicy`, `AnalyticsSnapshot`, `AuditLog`.
6. Tenant hardening applied: `User.organization`, `Client.organization`, `Ticket.organization` are non-null with tenant-leading indexes and tenant-scoped uniqueness constraints.

## 5) Production Readiness Checklist

1. API-first routing and Next.js entrypoint: Complete.
2. JWT auth with rotating refresh and reuse detection: Complete.
3. Tenant isolation in API and service layer: Complete for v2 ticket/automation/webhook domain.
4. RBAC checks for required mutation domains (`ticket.create`, `ticket.update`, `ticket.transition`, `ticket.comment`, `automation.manage`, `webhook.manage`): Complete.
5. Legacy mutation endpoints disabled by default: Complete for routed endpoints and active POST handlers.
6. Automation trigger -> condition -> action -> async execution logging: Complete baseline.
7. Realtime tenant and permission enforcement before ticket channel join: Complete.
8. Observability (`structured logs`, Prometheus request/task/error metrics, `/metrics`): Complete baseline.
9. DevOps baseline (`Dockerfile.api`, Next.js Dockerfile, production compose example, CI checks): Complete baseline.
10. Verification tests for tenant isolation/RBAC/auth/ticket lifecycle/automation: Complete baseline (plus new transition and legacy mutation guard tests).

## 6) Open Follow-ups Before Full Legacy Removal

1. Add `/api/v1` parity for profile/settings/messages/notification management.
2. Remove `adminportal` and `employeeportal` after parity and user migration.
3. Delete deprecated `frontend/` workspace after cutover freeze.
4. Expand automated tests to cover websocket event authorization and full notification/message API once added.
