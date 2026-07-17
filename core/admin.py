from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.utils.translation import gettext_lazy as _

from .models import APIKey
from .models import AuditLog
from .models import AutomationRule
from .models import Client
from .models import Comment
from .models import Message
from .models import Notification
from .models import Organization
from .models import OrganizationMembership
from .models import PlatformPermission
from .models import Role
from .models import RolePermission
from .models import SLAPolicy
from .models import SystemSetting
from .models import Team
from .models import TeamMembership
from .models import TicketTransitionHistory
from .models import Ticket
from .models import User
from .models import UserRole
from .models import WebhookDelivery
from .models import WebhookEndpoint
from .models import WorkflowStatus
from .models import WorkflowTransition
from .models import AnalyticsSnapshot
from .models import AutomationExecution


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    model = User
    list_display = ("email", "username", "role", "organization", "is_staff", "is_superuser")
    list_filter = ("role", "organization", "is_staff", "is_superuser")
    search_fields = ("email", "username")
    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("username", "first_name", "last_name", "organization", "team")}),
        (_("Role info"), {"fields": ("role", "specialization", "status")}),
        (_("Permissions"), {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "username", "password1", "password2", "role", "organization", "is_staff", "is_superuser"),
            },
        ),
    )


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "organization", "priority", "status", "technician")
    list_filter = ("organization", "priority", "status")
    search_fields = ("title", "description", "client__name", "client__email")

    def save_model(self, request, obj, form, change):
        is_new_assignment = False

        if change:
            old_obj = Ticket.objects.get(pk=obj.pk)
            if old_obj.technician != obj.technician and obj.technician:
                is_new_assignment = True
        elif obj.technician:
            is_new_assignment = True

        if not obj.pk:
            obj.creator = request.user

        super().save_model(request, obj, form, change)

        if is_new_assignment and obj.technician:
            Notification.objects.create(
                user=obj.technician,
                content=f"You have been assigned to Ticket #{obj.id}: '{obj.title}'",
                url=f"/admin/tickets/view/{obj.id}/",
            )
            if obj.technician.email_notifications_enabled and obj.technician.notify_on_assignment:
                try:
                    send_mail(
                        subject="New Ticket Assignment",
                        message=(
                            f"You have been assigned to Ticket #{obj.id}: '{obj.title}'.\n\n"
                            "Please log in to view the details."
                        ),
                        from_email="no-reply@ticket.local",
                        recipient_list=[obj.technician.email],
                        fail_silently=False,
                    )
                except Exception:
                    pass


@admin.register(SystemSetting)
class SystemSettingAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SystemSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "plan", "is_active", "created_at")
    search_fields = ("name", "slug", "domain")


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "is_default", "created_at")
    search_fields = ("name",)
    list_filter = ("organization", "is_default")


@admin.register(PlatformPermission)
class PlatformPermissionAdmin(admin.ModelAdmin):
    list_display = ("code", "category", "name")
    search_fields = ("code", "name")
    list_filter = ("category",)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "is_system", "created_at")
    list_filter = ("organization", "is_system")
    search_fields = ("name",)


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "key_prefix", "rate_limit_per_minute", "last_used_at", "revoked_at")
    list_filter = ("organization",)
    search_fields = ("name", "key_prefix")
    readonly_fields = ("hashed_key",)


admin.site.register(Client)
admin.site.register(Notification)
admin.site.register(Message)
admin.site.register(Comment)
admin.site.register(RolePermission)
admin.site.register(UserRole)
admin.site.register(TeamMembership)
admin.site.register(OrganizationMembership)
admin.site.register(WorkflowStatus)
admin.site.register(WorkflowTransition)
admin.site.register(AutomationRule)
admin.site.register(AutomationExecution)
admin.site.register(SLAPolicy)
admin.site.register(TicketTransitionHistory)
admin.site.register(WebhookEndpoint)
admin.site.register(WebhookDelivery)
admin.site.register(AnalyticsSnapshot)
admin.site.register(AuditLog)

# Keep Django's default Group registration available for compatibility.
admin.site.unregister(Group)
admin.site.register(Group)
