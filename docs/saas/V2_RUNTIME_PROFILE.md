# v2 Runtime Profile (Required)

## Purpose

Defines the only supported local and production runtime baseline for the reset program.

## Mandatory Components

1. PostgreSQL 16+ as primary transactional database.
2. Redis 7+ for cache, queue broker, and pub/sub.
3. MinIO/S3-compatible object storage for file assets.
4. Django backend runtime exposing `/api/v1`.
5. Next.js frontend runtime consuming `/api/v1`.
6. Celery workers for async automation and integration tasks.
7. Channels/WebSocket runtime for realtime ticket events.

## Unsupported Runtime Paths

1. SQLite as application runtime.
2. SQL Server as application runtime.
3. Direct template mutation paths for migrated features.

## Required Environment Variables

1. `DATABASE_URL=postgresql://<user>:<password>@<host>:<port>/<db>`
2. `REDIS_URL=redis://<host>:<port>/<db>`
3. `CELERY_BROKER_URL` (defaults to `REDIS_URL` when omitted)
4. `CELERY_RESULT_BACKEND` (defaults to `REDIS_URL` when omitted)
5. `SECRET_KEY`
6. `DEBUG`
7. `ALLOWED_HOSTS`
8. `CORS_ALLOWED_ORIGINS`

## Local Baseline

1. Start infra with `scripts/saas/bootstrap-local.ps1`.
2. Use `infrastructure/docker-compose.saas.local.yml`.
3. Run migrations before local API and frontend development.

## Production Baseline

1. Strict secret management and rotation.
2. TLS termination and secure cookie policies.
3. Structured logs + metrics + traces enabled by default.
4. SLO dashboards configured before broad traffic cutover.
