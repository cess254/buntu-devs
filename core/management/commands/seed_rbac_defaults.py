from django.core.management.base import BaseCommand

from core.models import Organization
from core.models import PlatformPermission
from core.models import Role
from core.models import RolePermission


DEFAULT_PERMISSIONS = [
    ("ticket.create", "Create ticket", "ticket"),
    ("ticket.read", "Read ticket", "ticket"),
    ("ticket.update", "Update ticket", "ticket"),
    ("ticket.transition", "Transition ticket status", "ticket"),
    ("ticket.comment", "Comment on ticket", "ticket"),
    ("ticket.assign", "Assign ticket", "ticket"),
    ("ticket.escalate", "Escalate ticket", "ticket"),
    ("ticket.delete", "Delete ticket", "ticket"),
    ("ticket.export", "Export ticket data", "ticket"),
    ("ticket.comment_private", "Write internal comment", "ticket"),
    ("ticket.analytics", "Read ticket analytics", "analytics"),
    ("automation.manage", "Manage automation", "automation"),
    ("automation.read", "Read automation rules", "automation"),
    ("automation.write", "Write automation rules", "automation"),
    ("analytics.read", "Read analytics APIs", "analytics"),
    ("webhook.manage", "Manage webhooks", "integrations"),
    ("user.manage", "Manage users", "user"),
    ("user.profile", "Read/update own profile", "user"),
    ("user.password.change", "Change own password", "user"),
    ("user.settings", "Read/update own settings", "user"),
    ("notification.manage", "Manage own notifications", "notification"),
    ("message.read", "Read own messages", "message"),
    ("message.send", "Send messages", "message"),
    ("rbac.read", "Read RBAC state", "rbac"),
]

ROLE_PERMISSION_MAP = {
    "ADMIN": {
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
    "MANAGER": {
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
    "AGENT": {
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
        "rbac.read",
    },
    "CLIENT": {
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
    "OBSERVER": {
        "ticket.read",
        "user.profile",
        "user.password.change",
        "user.settings",
        "notification.manage",
        "message.read",
    },
}


class Command(BaseCommand):
    help = "Seed default SaaS RBAC permissions and roles."

    def add_arguments(self, parser):
        parser.add_argument(
            "--org-slug",
            default="",
            help="Optional organization slug. If omitted, creates global system roles.",
        )

    def handle(self, *args, **options):
        organization = None
        if options["org_slug"]:
            organization = Organization.objects.filter(slug=options["org_slug"]).first()
            if not organization:
                self.stderr.write(self.style.ERROR("Organization slug not found."))
                return

        created_perms = 0
        for code, name, category in DEFAULT_PERMISSIONS:
            _, created = PlatformPermission.objects.get_or_create(
                code=code,
                defaults={"name": name, "category": category},
            )
            if created:
                created_perms += 1

        created_roles = 0
        linked_permissions = 0
        for role_name, permission_codes in ROLE_PERMISSION_MAP.items():
            role, created = Role.objects.get_or_create(
                organization=organization,
                name=role_name,
                defaults={"is_system": True},
            )
            if created:
                created_roles += 1

            for code in permission_codes:
                permission = PlatformPermission.objects.get(code=code)
                _, rp_created = RolePermission.objects.get_or_create(role=role, permission=permission)
                if rp_created:
                    linked_permissions += 1

        scope = organization.slug if organization else "global"
        self.stdout.write(self.style.SUCCESS(f"RBAC seed complete for scope: {scope}"))
        self.stdout.write(f"Permissions created: {created_perms}")
        self.stdout.write(f"Roles created: {created_roles}")
        self.stdout.write(f"Role-permission links created: {linked_permissions}")
