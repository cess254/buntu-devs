# Legacy Deprecation Policy (Hard Cutover Program)

## Policy Statement

1. Compatibility with replaced legacy routes is intentionally time-boxed.
2. Legacy templates remain only for untouched modules during migration window.
3. At Stage 8 cutover, replaced legacy mutation routes are retired.

## Scope

This policy applies to:

1. Legacy template-driven mutation endpoints.
2. Legacy route aliases retained only for backward navigation convenience.
3. Legacy view/controller business logic for migrated domains.

## Timeline

1. Week 1: freeze new non-critical features in legacy paths.
2. Weeks 5-11: migrate core workflows to Next.js + `/api/v1`.
3. Week 12: route primary traffic to v2 and disable replaced legacy paths.

## Change Rules

1. New business logic must be implemented in v2 services only.
2. Any legacy change must be either:
   - critical bug fix
   - migration adapter
   - cutover safety patch.
3. Replaced routes should return explicit deprecation responses or redirects during transition, then be removed.

## Communication Requirements

1. Publish route deprecation schedule before cutover.
2. Notify internal users and integrators of retirement dates.
3. Provide replacement `/api/v1` endpoint mapping in release notes.

## Exception Process

1. Exceptions require product + platform approval.
2. Each exception must include:
   - expiry date
   - owner
   - rollback plan.

## Post-Cutover Enforcement

1. Re-introduction of retired legacy mutation routes is not allowed.
2. Emergency rollback follows documented rollback playbook only.
3. Any temporary compatibility bridge after cutover must have explicit end date and owner.
