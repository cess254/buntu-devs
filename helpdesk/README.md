# Helpdesk v2 Workspace

This directory is the active parallel-track workspace for the SaaS reset.

## Program Rules

1. New business logic belongs in v2 service modules.
2. Legacy modules are adapters only for migrated functionality.
3. Tenant scoping is mandatory for all tenant-owned data access.
4. RBAC checks must exist at API + service boundary.
5. Frontend must consume `/api/v1` only.

## Layout

1. `apps/`: domain ownership modules.
2. `frontend/`: Next.js app for v2 UI.
3. `infrastructure/`: runtime and operational adapters.
4. `config/`: v2 configuration strategy.
5. `scripts/`: migration/cutover helpers.
