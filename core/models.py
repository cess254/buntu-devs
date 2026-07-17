from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings
from django.utils import timezone
import hashlib
import secrets


# Custom User Manager
class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("Email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra_fields)

#add bio data user
# Custom User Model
# Custom User Model
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
  # if you have a custom manager

import datetime



class Organization(models.Model):
    PLAN_CHOICES = (
        ("starter", "Starter"),
        ("growth", "Growth"),
        ("enterprise", "Enterprise"),
    )

    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True)
    domain = models.CharField(max_length=255, blank=True, null=True)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="starter")
    branding_settings = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Team(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="teams")
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "name")
        ordering = ["name"]

    def __str__(self):
        return f"{self.organization.name} - {self.name}"


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('employee', 'Employee'),
        ('client', 'Client'),
        ('observer', 'Observer'),
    )
    
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('locked', 'Locked'),
    )

    username = models.CharField(max_length=150, unique=False, blank=True, null=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="users")
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name="members")
    specialization = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    phone_number = models.CharField(max_length=20, blank=True, null=True)

    # Account & Security
    two_factor_enabled = models.BooleanField(default=False)

    # Notifications & Communication Preferences
    email_notifications_enabled = models.BooleanField(default=False)
    email_new_ticket_assigned = models.BooleanField(default=False)
    email_ticket_status_change = models.BooleanField(default=False)
    email_new_comment = models.BooleanField(default=False)
    notify_on_assignment = models.BooleanField(default=False)
    notify_on_completion = models.BooleanField(default=False)
    notify_on_new_comment = models.BooleanField(default=False)
    notify_on_sla_breach = models.BooleanField(default=False)
    in_app_notifications_enabled = models.BooleanField(default=True)
    desktop_new_ticket_assigned = models.BooleanField(default=False)
    desktop_ticket_status_change = models.BooleanField(default=False)
    desktop_new_comment = models.BooleanField(default=False)
    default_comment_visibility = models.CharField(max_length=10, choices=[('public', 'Public'), ('private', 'Private')], default='public')
    notify_on_comment_reply = models.BooleanField(default=False)
    notify_on_mention = models.BooleanField(default=False)

    # Ticket Management Preferences
    default_ticket_view = models.CharField(max_length=20, default='open')
    default_ticket_sorting = models.CharField(max_length=20, default='newest')
    default_ticket_priority = models.CharField(max_length=10, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('urgent', 'Urgent')], default='medium')
    default_ticket_admin = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='default_assigned_tickets', limit_choices_to={'role': 'admin'})
    sla_reminder_threshold = models.IntegerField(default=30)

    # Personalization & Display Preferences
    theme_preference = models.CharField(max_length=10, choices=[('light', 'Light'), ('dark', 'Dark')], default='light')
    accent_color = models.CharField(max_length=7, default="#007bff")
    language_preference = models.CharField(max_length=10, default="en")
    timezone_preference = models.CharField(max_length=50, default="UTC")
    date_format_preference = models.CharField(max_length=20, default="Y-m-d")
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    # Account Lockout Fields
    failed_login_attempts = models.IntegerField(default=0)
    lockout_until = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        indexes = [
            models.Index(fields=["organization", "role"]),
            models.Index(fields=["organization", "status"]),
        ]

    def is_locked(self):
        if self.status == 'locked' and self.lockout_until and self.lockout_until > datetime.datetime.now(datetime.timezone.utc):
            return True
        # If lockout_until has passed, or status is not 'locked', reset status and attempts
        if self.status == 'locked' and self.lockout_until and self.lockout_until <= datetime.datetime.now(datetime.timezone.utc):
            self.status = 'active'
            self.failed_login_attempts = 0
            self.lockout_until = None
            self.save()
        return False

    def __str__(self):
        return f"{self.email} ({self.role})"


class Client(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client_profile', null=True, blank=True)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="clients")
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        unique_together = ("organization", "email")
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "-created_at"]),
        ]

    def __str__(self):
        return self.name


class Ticket(models.Model):
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('pending_approval', 'Pending Approval'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="tickets")
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets")
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='created_tickets',
        on_delete=models.CASCADE
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='assigned_tickets',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='tickets_assigned_to_me',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    deadline = models.DateTimeField(null=True, blank=True)
    
    # UPDATED HERE
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    issue_description = models.TextField(null=True, blank=True)
    solution = models.TextField(null=True, blank=True)
    signoff_attachment = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "-created_at"]),
            models.Index(fields=["organization", "status", "-created_at"]),
            models.Index(fields=["organization", "priority", "-created_at"]),
            models.Index(fields=["organization", "technician", "status", "-created_at"]),
        ]

    def __str__(self):
        return self.title


# Notification Model
class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    content = models.TextField()
    url = models.URLField(blank=True)
    target_id = models.IntegerField(null=True, blank=True)
    target_type = models.CharField(max_length=50, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Notification for {self.user.email}'


# Message Thread Model
class MessageThread(models.Model):
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Message Thread between {", ".join([p.email for p in self.participants.all()])}'


# Message Model
class Message(models.Model):
    thread = models.ForeignKey('MessageThread', on_delete=models.CASCADE, null=True, blank=True)
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f'Message from {self.sender.email}'


# Email Log Model
class EmailLog(models.Model):
    subject = models.CharField(max_length=255)
    body = models.TextField()
    recipients = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=32, default='sent')

    def __str__(self):
        return f'EmailLog: {self.subject} to {self.recipients}'

class EmailNotificationSetting(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='email_notification_setting')
    enabled = models.BooleanField(default=True)
    notify_on_assignment = models.BooleanField(default=True)
    notify_on_completion = models.BooleanField(default=True)
    notify_on_status_change = models.BooleanField(default=True)
    notify_on_approval = models.BooleanField(default=True)
    notify_on_rejection = models.BooleanField(default=True)
    notify_on_reassignment = models.BooleanField(default=True)
    notify_on_employee_status = models.BooleanField(default=True)

    def __str__(self):
        return f"EmailNotificationSetting for {self.user.email}"

class TicketConfigurationProfile(models.Model):
    name = models.CharField(max_length=100, unique=True)
    default_priority = models.CharField(
        max_length=10,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
        default='medium'
    )
    default_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('pending_approval', 'Pending Approval'),
            ('completed', 'Completed'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    auto_assignment_rules = models.TextField(
        blank=True,
        null=True,
        help_text="JSON or text rules for automatic ticket assignment."
    )
    automatic_reassignment_settings = models.TextField(
        blank=True,
        null=True,
        help_text="JSON or text rules for automatic ticket reassignment."
    )
    is_active = models.BooleanField(default=False) # To mark one as active
    pending_color = models.CharField(max_length=7, default="#FFA500", help_text="Hex color for 'Pending' status")
    pending_approval_color = models.CharField(max_length=7, default="#ADD8E6", help_text="Hex color for 'Pending Approval' status")
    completed_color = models.CharField(max_length=7, default="#008000", help_text="Hex color for 'Completed' status")
    rejected_color = models.CharField(max_length=7, default="#FF0000", help_text="Hex color for 'Rejected' status")
    high_priority_color = models.CharField(max_length=7, default="#FF0000", help_text="Hex color for 'High Priority' tickets")
    medium_priority_color = models.CharField(max_length=7, default="#FFA500", help_text="Hex color for 'Medium Priority' tickets")
    low_priority_color = models.CharField(max_length=7, default="#ADD8E6", help_text="Hex color for 'Low Priority' tickets")
    created_at = models.DateTimeField(auto_now_add=True) # New field for creation timestamp
   
    def clean(self):
        # The logic for ensuring only one active profile is handled in the view (set_active_ticket_profile)
        # to avoid conflicts with model-level validation during specific update scenarios.
        pass 
    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields', None)
        if not update_fields or 'name' in update_fields:
            self.full_clean() # Call clean method to enforce validation only if 'name' is being updated or no specific fields are provided
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class SystemSetting(models.Model):
    DATE_FORMAT_CHOICES = [
        ('Y-m-d', 'YYYY-MM-DD'),
        ('m/d/Y', 'MM/DD/YYYY'),
        ('d/m/Y', 'DD/MM/YYYY'),
        ('F j, Y', 'Month Day, Year'),
        ('M d, Y', 'Mon Day, Year'),
        ('j M Y', 'Day Mon Year'),
        ('Y-m-d H:i:s', 'YYYY-MM-DD HH:MM:SS '),
    ]

    system_name = models.CharField(max_length=100, default="Ticket Management System")
    system_logo = models.ImageField(upload_to="system_logos/", null=True, blank=True)
    default_theme = models.CharField(max_length=10, choices=[('light','Light'),('dark','Dark'),('auto','Auto')], default='light')
    timezone = models.CharField(max_length=50, default="UTC")
    date_format = models.CharField(max_length=20, choices=DATE_FORMAT_CHOICES, default="Y-m-d")
    language = models.CharField(max_length=10, default="en")
    maintenance_mode = models.BooleanField(default=False)


    # Ticket Comment Settings
    enable_ticket_comments = models.BooleanField(default=True)
    comments_length = models.IntegerField(default=500)
    mention_clients = models.BooleanField(default=True)
    mention_employees = models.BooleanField(default=True)
    mention_admins = models.BooleanField(default=True)
    enable_comments_pin = models.BooleanField(default=True)
    enable_comment_bookmarks = models.BooleanField(default=True)
    enable_comment_likes = models.BooleanField(default=True)
    comments_public_by_default = models.BooleanField(default=True)

    # Users & Authentication Settings
    password_min_length = models.IntegerField(default=8)
    account_lockout_attempts = models.IntegerField(default=5)
    account_lockout_duration_minutes = models.IntegerField(default=15)
    session_timeout_minutes = models.IntegerField(default=30)
    two_factor_authentication_enabled = models.BooleanField(default=False)
    new_user_default_role = models.CharField(max_length=10, choices=[('client', 'Client'), ('employee', 'Employee')], default='client')
    user_status_management_enabled = models.BooleanField(default=True)

    # Notifications & Email Settings
    default_from_email = models.EmailField(max_length=255, blank=True, null=True)
    smtp_host = models.CharField(max_length=255, blank=True, null=True)
    smtp_port = models.IntegerField(blank=True, null=True)
    smtp_username = models.CharField(max_length=255, blank=True, null=True)
    smtp_password = models.CharField(max_length=255, blank=True, null=True)
    smtp_use_tls = models.BooleanField(default=True)
    smtp_use_ssl = models.BooleanField(default=False)
    email_templates_path = models.CharField(max_length=255, blank=True, null=True)
    notification_preferences_enabled = models.BooleanField(default=True)
    global_notification_method = models.CharField(max_length=30, choices=[('email', 'Email'), ('email_and_messages', 'Email & Messages'), ('email_and_notifications', 'Email & Notifications'), ('in_app', 'In-App'), ('messages', 'Messages')], default='email')
    send_new_user_welcome_email = models.BooleanField(default=True)

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.smtp_use_tls and self.smtp_use_ssl:
            # If both are checked, prioritize TLS and uncheck SSL
            self.smtp_use_ssl = False
            raise ValidationError("Both 'Use TLS' and 'Use SSL' cannot be enabled simultaneously. Prioritizing TLS.")

    def __str__(self):
        return self.system_name


class Comment(models.Model):
    ticket = models.ForeignKey(Ticket, related_name='comments', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField()
    is_public = models.BooleanField(default=True)
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    is_pinned = models.BooleanField(default=False)
    bookmarked_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='bookmarked_comments', blank=True)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_comments', blank=True)
    likes_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.user:
            return f'Comment by {self.user.email} on {self.ticket.title}'
        elif self.client:
            return f'Comment by {self.client.name} on {self.ticket.title}'
        return f'Anonymous comment on {self.ticket.title}'

    def get_descendant_count(self):
        """Recursively counts all replies (direct and indirect) to this comment."""
        count = self.replies.count()
        for reply in self.replies.all():
            count += reply.get_descendant_count()
        return count

    class Meta:
        ordering = ['-is_pinned', '-created_at']


class TeamMembership(models.Model):
    ROLE_CHOICES = (
        ("member", "Member"),
        ("lead", "Lead"),
    )

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="team_memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="team_memberships")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="member")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("team", "user")

    def __str__(self):
        return f"{self.user.email} in {self.team.name}"


class OrganizationMembership(models.Model):
    ROLE_CHOICES = (
        ("owner", "Owner"),
        ("admin", "Admin"),
        ("member", "Member"),
        ("viewer", "Viewer"),
    )

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organization_memberships")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="member")
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_org_memberships",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("organization", "user")
        indexes = [
            models.Index(fields=["organization", "is_active"]),
            models.Index(fields=["user", "is_active"]),
        ]

    def __str__(self):
        return f"{self.user.email} @ {self.organization.slug}"


class PlatformPermission(models.Model):
    code = models.CharField(max_length=120, unique=True)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=80, default="general")
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["category", "code"]

    def __str__(self):
        return self.code


class Role(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="roles", null=True, blank=True)
    name = models.CharField(max_length=60)
    is_system = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "name")
        ordering = ["name"]

    def __str__(self):
        org = self.organization.name if self.organization else "global"
        return f"{org}:{self.name}"


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(PlatformPermission, on_delete=models.CASCADE, related_name="permission_roles")

    class Meta:
        unique_together = ("role", "permission")


class UserRole(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_users")
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_user_roles",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "role")


class WorkflowStatus(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="workflow_statuses")
    code = models.CharField(max_length=50)
    label = models.CharField(max_length=100)
    ordering = models.PositiveIntegerField(default=0)
    is_start = models.BooleanField(default=False)
    is_terminal = models.BooleanField(default=False)

    class Meta:
        unique_together = ("organization", "code")
        ordering = ["organization_id", "ordering", "code"]

    def __str__(self):
        return f"{self.organization.name}:{self.code}"


class WorkflowTransition(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="workflow_transitions")
    name = models.CharField(max_length=120)
    from_status = models.ForeignKey(WorkflowStatus, on_delete=models.CASCADE, related_name="from_transitions")
    to_status = models.ForeignKey(WorkflowStatus, on_delete=models.CASCADE, related_name="to_transitions")
    conditions = models.JSONField(default=dict, blank=True)
    allow_roles = models.ManyToManyField(Role, blank=True, related_name="workflow_transitions")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "name")

    def __str__(self):
        return f"{self.name}: {self.from_status.code} -> {self.to_status.code}"


class AutomationRule(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="automation_rules")
    name = models.CharField(max_length=160)
    version = models.PositiveIntegerField(default=1)
    trigger = models.CharField(max_length=80)
    conditions = models.JSONField(default=dict, blank=True)
    actions = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("organization", "name")
        indexes = [
            models.Index(fields=["organization", "trigger", "is_active"]),
        ]
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.organization.name}:{self.name}"


class APIKey(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="api_keys")
    name = models.CharField(max_length=120)
    key_prefix = models.CharField(max_length=12, db_index=True)
    hashed_key = models.CharField(max_length=64, unique=True)
    scopes = models.JSONField(default=list, blank=True)
    rate_limit_per_minute = models.PositiveIntegerField(default=120)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @staticmethod
    def create_key(organization, name, created_by=None, scopes=None, rate_limit_per_minute=120):
        raw_key = secrets.token_urlsafe(32)
        hashed_key = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
        key = APIKey.objects.create(
            organization=organization,
            name=name,
            key_prefix=raw_key[:10],
            hashed_key=hashed_key,
            created_by=created_by,
            scopes=scopes or [],
            rate_limit_per_minute=rate_limit_per_minute,
        )
        return key, raw_key

    def check_key(self, raw_key):
        return self.hashed_key == hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    @property
    def is_active(self):
        return self.revoked_at is None

    def __str__(self):
        return f"{self.organization.name}:{self.name}"


class AuditLog(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=120)
    target_type = models.CharField(max_length=120, blank=True, null=True)
    target_id = models.CharField(max_length=120, blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} @ {self.created_at.isoformat()}"


class SLAPolicy(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="sla_policies")
    name = models.CharField(max_length=120)
    first_response_target_minutes = models.PositiveIntegerField(default=60)
    resolution_target_minutes = models.PositiveIntegerField(default=480)
    business_hours = models.JSONField(default=dict, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("organization", "name")
        indexes = [
            models.Index(fields=["organization", "is_active"]),
            models.Index(fields=["organization", "is_default"]),
        ]
        ordering = ["organization_id", "name"]

    def __str__(self):
        return f"{self.organization.name}:{self.name}"


class TicketTransitionHistory(models.Model):
    TRIGGER_TYPE_CHOICES = (
        ("manual", "Manual"),
        ("api", "API"),
        ("automation", "Automation"),
    )

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="ticket_transitions")
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="transition_history")
    from_status = models.CharField(max_length=30)
    to_status = models.CharField(max_length=30)
    reason = models.TextField(blank=True, null=True)
    trigger_type = models.CharField(max_length=20, choices=TRIGGER_TYPE_CHOICES, default="manual")
    triggered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "ticket", "-created_at"]),
            models.Index(fields=["organization", "to_status", "-created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ticket {self.ticket_id}: {self.from_status} -> {self.to_status}"


class AutomationExecution(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("running", "Running"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("dead_letter", "Dead Letter"),
    )

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="automation_executions")
    rule = models.ForeignKey(AutomationRule, on_delete=models.SET_NULL, null=True, blank=True, related_name="executions")
    ticket = models.ForeignKey(Ticket, on_delete=models.SET_NULL, null=True, blank=True, related_name="automation_executions")
    trigger_event = models.CharField(max_length=80, blank=True, null=True)
    trigger_payload = models.JSONField(default=dict, blank=True)
    action_results = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    attempt = models.PositiveIntegerField(default=0)
    idempotency_key = models.CharField(max_length=120, null=True, blank=True, db_index=True)
    error_message = models.TextField(blank=True, null=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "status", "-created_at"]),
            models.Index(fields=["organization", "idempotency_key"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.organization.name}:{self.status}"


class WebhookEndpoint(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="webhooks")
    name = models.CharField(max_length=120)
    target_url = models.URLField(max_length=500)
    signing_secret = models.CharField(max_length=128)
    subscribed_events = models.JSONField(default=list, blank=True)
    timeout_seconds = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("organization", "name")
        indexes = [
            models.Index(fields=["organization", "is_active"]),
        ]
        ordering = ["organization_id", "name"]

    def __str__(self):
        return f"{self.organization.name}:{self.name}"


class WebhookDelivery(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("retrying", "Retrying"),
        ("dead_letter", "Dead Letter"),
    )

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="webhook_deliveries")
    webhook = models.ForeignKey(WebhookEndpoint, on_delete=models.CASCADE, related_name="deliveries")
    event_type = models.CharField(max_length=80)
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    http_status = models.PositiveSmallIntegerField(null=True, blank=True)
    attempt = models.PositiveIntegerField(default=0)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "status", "next_retry_at"]),
            models.Index(fields=["webhook", "-created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.webhook.name}:{self.status}"


class AnalyticsSnapshot(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="analytics_snapshots")
    metric_key = models.CharField(max_length=120)
    period_start = models.DateField()
    period_end = models.DateField()
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "metric_key", "period_start", "period_end")
        indexes = [
            models.Index(fields=["organization", "metric_key", "-period_end"]),
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.organization.name}:{self.metric_key}:{self.period_end}"
