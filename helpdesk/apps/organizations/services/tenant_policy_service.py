from core.services.tenant import TenantResolutionError
from core.services.tenant import resolve_user_organization


def assert_tenant_access(user, organization):
    resolved = resolve_user_organization(user)
    if resolved.id != organization.id:
        raise TenantResolutionError("Cross-tenant access denied.")
    return True

