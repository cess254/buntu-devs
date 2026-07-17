from core.models import Organization
from core.models import OrganizationMembership


class TenantResolutionError(Exception):
    pass


def resolve_user_organization(user, requested_org_id=None):
    """
    Resolve active tenant for a user.
    Priority:
    1) explicit requested org id if user is an active member there
    2) user's primary organization field (legacy compatibility)
    3) first active membership organization
    """
    if not user or not getattr(user, "is_authenticated", False):
        raise TenantResolutionError("Unauthenticated user.")

    if requested_org_id is not None:
        membership = (
            OrganizationMembership.objects.select_related("organization")
            .filter(user=user, organization_id=requested_org_id, is_active=True, organization__is_active=True)
            .first()
        )
        if membership:
            return membership.organization
        raise TenantResolutionError("User is not an active member of requested organization.")

    organization = getattr(user, "organization", None)
    if organization and organization.is_active:
        return organization

    membership = (
        OrganizationMembership.objects.select_related("organization")
        .filter(user=user, is_active=True, organization__is_active=True)
        .order_by("organization_id")
        .first()
    )
    if membership:
        return membership.organization

    raise TenantResolutionError("User has no active organization assignment.")


def resolve_organization_by_id(org_id):
    organization = Organization.objects.filter(id=org_id, is_active=True).first()
    if not organization:
        raise TenantResolutionError("Organization not found or inactive.")
    return organization
