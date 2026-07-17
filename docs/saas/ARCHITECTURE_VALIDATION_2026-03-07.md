# Architecture Validation and Migration Map (2026-03-07)

## 1) Repository Inventory

### Django Apps
1. `core` (primary domain, API, auth, tenant, RBAC, observability, realtime).
2. `adminportal` (legacy Django template portal, now largely read-only).
3. `employeeportal` (legacy Django template portal, now largely read-only).
4. Third-party runtime apps: `rest_framework`, `rest_framework_simplejwt.token_blacklist`, `channels`, `django_celery_beat`, `django_celery_results`, `allauth`, `django_filters`, `corsheaders`, plus Django defaults.

### Service Layers
1. `core/services/ticket_domain.py`.
2. `core/services/tenant.py`.
3. `core/services/rbac.py`.
4. `helpdesk/apps/automation/services/rule_engine.py`.
5. `helpdesk/apps/tickets/services/ticket_service.py` (scaffold).
6. `helpdesk/apps/organizations/services/tenant_policy_service.py` (scaffold).

### API Layer
1. `core/api_urls.py` and `core/api_views.py` expose `/api/v1`.
2. JWT auth in `auth_login`, `auth_refresh`, `auth_logout`.
3. Ticket, comments, transitions, automations, SLA analytics, webhook endpoints.

### Next.js Frontends
1. Primary: `helpdesk/frontend`.
2. Deprecated candidate: `frontend`.

## 2) System Route Map

### Frontend Routes (Primary)
1. `/` -> redirects to `/tickets` in `helpdesk/frontend`.
2. `/login`.
3. `/tickets`.
4. `/tickets/[id]`.

### Frontend Routes (Deprecated Candidate)
1. `frontend/app/page.tsx` (`/`).
2. `frontend/app/login/page.tsx` (`/login`).
3. `frontend/app/tickets/page.tsx` (`/tickets`).
4. `frontend/app/tickets/[id]/page.tsx` (`/tickets/[id]`).

### API Routes (`/api/v1`)
1. `GET /health/`.
2. `POST /auth/login/`.
3. `POST /auth/refresh/`.
4. `POST /auth/logout/`.
5. `GET|POST|PATCH /tickets/`.
6. `GET|PATCH /tickets/{ticket_id}/`.
7. `GET|POST /tickets/{ticket_id}/comments/`.
8. `POST /tickets/{ticket_id}/transition/`.
9. `GET|POST /automations/`.
10. `GET /sla/policies/`.
11. `GET /analytics/sla/`.
12. `GET|POST /webhooks/`.
13. `GET /webhooks/deliveries/`.
14. `POST /webhooks/{webhook_id}/dispatch-test/`.
15. `GET /permissions/`.

### Legacy Template Routes
1. `admin/*` (template UI; mutation routes mapped to 410 or POST-blocked).
2. `employee/*` (template UI; mutation routes mapped to 410 or POST-blocked).
3. `legacy/login/` (session fallback login).
4. `signup/` and account activation links remain legacy identity flow.

## 3) Feature Migration Status

### Already in API
1. JWT login/refresh/logout.
2. Tenant-scoped ticket list/create/update/bulk update.
3. Ticket comments and transitions.
4. Automation create/list with async execution logs.
5. Webhook create/list/test dispatch with delivery logs.
6. SLA policies and SLA analytics endpoint.
7. Permission introspection endpoint.

### Legacy-only (No `/api/v1` endpoint yet)
1. Admin system settings/profile mutation forms.
2. Employee profile/settings mutation forms.
3. Template message-thread compose/send workflows.
4. Template notification bulk mark/delete workflows.
5. Template CSV report download flows.

### Partially Migrated
1. Legacy ticket detail/review pages still exist for read UX; POST mutation now blocked when `ENABLE_LEGACY_MUTATIONS=False`.
2. Legacy portal routes still mounted for read-only compatibility.
3. Two Next.js apps exist; one is now explicitly deprecated.

## 4) Primary Frontend Decision

### Comparison
1. `helpdesk/frontend`: JS stack, explicit token refresh retry, permission bootstrap, cleaner shell/navigation separation, active v2 docs, production Dockerfile.
2. `frontend`: TS stack, direct API wrapper without refresh retry, marked as deprecated candidate, overlaps features with less cutover alignment.

### Decision
1. Keep `helpdesk/frontend` as official v2 frontend.
2. Mark `frontend/` for deletion after final parity and release freeze.

## 5) Legacy Action -> API Mapping (Migration Table)

### Ticket and Comment Domain
1. Admin create ticket -> `POST /api/v1/tickets/`.
2. Admin update ticket metadata -> `PATCH /api/v1/tickets/{id}/`.
3. Admin/Employee transition ticket status -> `POST /api/v1/tickets/{id}/transition/`.
4. Admin/Employee add comment -> `POST /api/v1/tickets/{id}/comments/`.
5. Admin bulk ticket status update -> `PATCH /api/v1/tickets/`.
6. Admin review ticket POST comment -> `POST /api/v1/tickets/{id}/comments/`.

### Automation and Webhooks
1. Admin automation creation -> `POST /api/v1/automations/`.
2. Admin webhook management -> `GET|POST /api/v1/webhooks/`.
3. Admin webhook test dispatch -> `POST /api/v1/webhooks/{id}/dispatch-test/`.

### Legacy Mutations Without API Parity Yet (Design Targets)
1. Admin profile update/password -> design `PATCH /api/v1/users/me/` and `POST /api/v1/auth/password/change/`.
2. Admin system settings updates -> design `GET|PATCH /api/v1/settings/system/`.
3. Employee profile/preferences update -> design `PATCH /api/v1/users/me/preferences/`.
4. Message compose/thread reply -> design `POST /api/v1/messages/threads/{id}/messages/`.
5. Notification mark/read/delete -> design `POST /api/v1/notifications/{id}/read/` and bulk notification endpoints.

## 6) API-first Enforcement Summary

1. Root/login now redirect to Next.js (`/` and `/login`).
2. Legacy route-backed comment mutations in `core/urls.py` now return 410 deprecation response.
3. Remaining active legacy read pages with POST mutation handlers now block POST when `ENABLE_LEGACY_MUTATIONS=False`.
4. Legacy mutation behavior can be temporarily re-enabled only via explicit feature flag.
