# Ticket Management Platform (SaaS v2 Reset)

This repository is on a hybrid dual-track migration:

1. Build and route new capability through `/api/v1` and Next.js.
2. Keep legacy templates only as temporary adapters.
3. Execute hard cutover after migration window.

## Required Runtime Baseline

1. PostgreSQL (mandatory)
2. Redis
3. MinIO/S3-compatible storage

## Backend Quick Start

```bash
py -3.12 -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start local infra:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/saas/bootstrap-local.ps1
```

Configure env (example):

```env
DATABASE_URL=postgresql://helpdesk:helpdesk@127.0.0.1:5432/helpdesk
REDIS_URL=redis://127.0.0.1:6379/0
DEBUG=True
DEBUG_ALLOW_ALL_HOSTS=True
ALLOWED_HOSTS=127.0.0.1,localhost,host.docker.internal,0.0.0.0
FRONTEND_BASE_URL=http://127.0.0.1:3001
CORS_ALLOWED_ORIGINS=http://127.0.0.1:3001,http://localhost:3001,http://host.docker.internal:3001,http://127.0.0.1:8000,http://localhost:8000,http://host.docker.internal:8000
```

Run backend:

```bash
python manage.py migrate
python manage.py bootstrap_tenant_defaults
python manage.py seed_rbac_defaults
python manage.py runserver
```

Or use:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run-local.ps1
```

## One-Command Launcher (All Terminals)

```powershell
powershell -ExecutionPolicy Bypass -File scripts/saas/open-dev-terminals.ps1
```

Alternative wrapper (same behavior, simpler path):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run-all-terminals.ps1
```

Windows CMD wrapper:

```cmd
scripts\run-all-terminals.cmd
```

Django management command wrapper:

```powershell
python manage.py run_all_terminals --frontend-port 3001
```

## Frontend v2 (Next.js)

```bash
cd helpdesk/frontend
npm install
npm run dev
```

`helpdesk/frontend` is the official frontend for v2 cutover.
The top-level `frontend/` workspace is deprecated and retained only temporarily.

Optional env file: `helpdesk/frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Health check endpoint:

```text
http://127.0.0.1:8000/api/v1/health/
```

## API v1 Baseline

1. `POST /api/v1/auth/login/`
2. `POST /api/v1/auth/refresh/`
3. `POST /api/v1/auth/logout/`
4. `GET|POST|PATCH /api/v1/tickets/`
5. `GET|PATCH /api/v1/tickets/{id}/`
6. `GET|POST /api/v1/tickets/{id}/comments/`
7. `POST /api/v1/tickets/{id}/transition/`
8. `GET|POST /api/v1/automations/`
9. `GET /api/v1/sla/policies/`
10. `GET /api/v1/analytics/sla/`
11. `GET|POST /api/v1/webhooks/`
12. `GET /api/v1/webhooks/deliveries/`

## Program Documentation

1. `docs/saas/MASTER_ARCHITECTURE.md`
2. `docs/saas/IMPLEMENTATION_PROGRAM.md`
3. `docs/saas/MIGRATION_FROM_CURRENT_CODEBASE.md`
4. `docs/saas/V2_RUNTIME_PROFILE.md`
5. `docs/saas/MIGRATION_CHECKLIST.md`
6. `docs/saas/DEPRECATION_POLICY.md`
7. `docs/saas/REQUIRED_EXTERNALS_AND_OWNERSHIP.md`
8. `docs/saas/ARCHITECTURE_VALIDATION_2026-03-07.md`
9. `docs/saas/FINAL_SYSTEM_REPORT.md`
