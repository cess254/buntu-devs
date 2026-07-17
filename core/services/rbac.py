from core.models import RolePermission
from core.models import UserRole


LEGACY_ROLE_FALLBACK_PERMISSIONS = {
    "admin": {
        "ticket.create",
        "ticket.read",
        "ticket.update",
        "ticket.transition",
        "ticket.comment",
        "ticket.assign",
        "ticket.escalate",
        "ticket.delete",
        "ticket.export",
        "ticket.comment_private",
        "ticket.analytics",
        "automation.manage",
        "automation.read",
        "automation.write",
        "analytics.read",
        "webhook.manage",
        "user.manage",
        "user.profile",
        "user.password.change",
        "user.settings",
        "notification.manage",
        "message.read",
        "message.send",
        "rbac.read",
    },
    "manager": {
        "ticket.create",
        "ticket.read",
        "ticket.update",
        "ticket.transition",
        "ticket.comment",
        "ticket.assign",
        "ticket.escalate",
        "ticket.export",
        "ticket.comment_private",
        "ticket.analytics",
        "automation.manage",
        "automation.read",
        "automation.write",
        "analytics.read",
        "webhook.manage",
        "user.profile",
        "user.password.change",
        "user.settings",
        "notification.manage",
        "message.read",
        "message.send",
        "rbac.read",
    },
    "employee": {
        "ticket.create",
        "ticket.read",
        "ticket.update",
        "ticket.transition",
        "ticket.comment",
        "ticket.comment_private",
        "analytics.read",
        "user.profile",
        "user.password.change",
        "user.settings",
        "notification.manage",
        "message.read",
        "message.send",
    },
    "client": {
        "ticket.create",
        "ticket.read",
        "ticket.comment",
        "user.profile",
        "user.password.change",
        "user.settings",
        "notification.manage",
        "message.read",
        "message.send",
    },
    "observer": {
        "ticket.read",
        "user.profile",
        "user.password.change",
        "user.settings",
        "notification.manage",
        "message.read",
    },
}


def get_permission_codes_for_user(user, organization=None):
    if not user:
        return set()

    user_roles = UserRole.objects.select_related("role").filter(user=user)
    if organization is not None:
        user_roles = user_roles.filter(role__organization=organization) | user_roles.filter(
            role__organization__isnull=True
        )

    role_ids = list(user_roles.values_list("role_id", flat=True))
    permissions_set = set()

    if role_ids:
        permissions = RolePermission.objects.select_related("permission").filter(role_id__in=role_ids)
        permissions_set.update({rp.permission.code for rp in permissions})

    role_name = getattr(user, "role", "")
    permissions_set.update(LEGACY_ROLE_FALLBACK_PERMISSIONS.get(role_name, set()))
    return permissions_set


def has_permission(user, permission_code, organization=None):
    if user and user.is_superuser:
        return True
    return permission_code in get_permission_codes_for_user(user, organization=organization)
