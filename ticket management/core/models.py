from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.conf import settings
from django.utils import timezone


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

import datetime # Add this import at the top of the file



class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('employee', 'Employee'),
    )
    
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('locked', 'Locked'), # Added 'locked' status
    )

    username = models.CharField(max_length=150, unique=False, blank=True, null=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    phone_number = models.CharField(max_length=20, blank=True, null=True) # New: For profile information

    # Account & Security
    two_factor_enabled = models.BooleanField(default=False) # New: User-specific 2FA

    # Notifications & Communication Preferences
    email_notifications_enabled = models.BooleanField(default=False)
    email_new_ticket_assigned = models.BooleanField(default=False) # New
    email_ticket_status_change = models.BooleanField(default=False) # New
    email_new_comment = models.BooleanField(default=False) # New
    notify_on_assignment = models.BooleanField(default=False)
    notify_on_completion = models.BooleanField(default=False) # Existing, re-purposed for status change
    notify_on_new_comment = models.BooleanField(default=False) # New
    notify_on_sla_breach = models.BooleanField(default=False) # New
    in_app_notifications_enabled = models.BooleanField(default=True) # New
    desktop_new_ticket_assigned = models.BooleanField(default=False) # New
    desktop_ticket_status_change = models.BooleanField(default=False) # New
    desktop_new_comment = models.BooleanField(default=False) # New
    default_comment_visibility = models.CharField(max_length=10, choices=[('public', 'Public'), ('private', 'Private')], default='public') # New
    notify_on_comment_reply = models.BooleanField(default=False) # New
    notify_on_mention = models.BooleanField(default=False) # New

    # Ticket Management Preferences
    default_ticket_view = models.CharField(max_length=20, default='open') # New
    default_ticket_sorting = models.CharField(max_length=20, default='newest') # New
    default_ticket_priority = models.CharField(max_length=10, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('urgent', 'Urgent')], default='medium') # New
    default_ticket_admin = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='default_assigned_tickets', limit_choices_to={'role': 'admin'}) # New
    sla_reminder_threshold = models.IntegerField(default=30) # New

    # Personalization & Display Preferences
    theme_preference = models.CharField(max_length=10, choices=[('light', 'Light'), ('dark', 'Dark')], default='light') # New
    accent_color = models.CharField(max_length=7, default="#007bff") # New
    language_preference = models.CharField(max_length=10, default="en") # New
    timezone_preference = models.CharField(max_length=50, default="UTC") # New
    date_format_preference = models.CharField(max_length=20, default="Y-m-d") # New
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True) # New field for profile picture

    # Account Lockout Fields
    failed_login_attempts = models.IntegerField(default=0)
    lockout_until = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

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

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client_profile', null=True, blank=True) # Link to User model
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True) # Ensure email is unique for clients
    phone = models.CharField(max_length=20, blank=True, null=True) # Make phone optional
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active') # New status field
    created_at = models.DateTimeField(default=timezone.now, editable=False)

    def __str__(self):
        return self.name


class Ticket(models.Model):
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),                # Ticket created but not worked on
        ('pending_approval', 'Pending Approval'),  # Technician completed and submitted
        ('completed', 'Completed'),            # Admin approved the solution
        ('rejected', 'Rejected'),              # Admin rejected the solution
    ]

    title = models.CharField(max_length=255)
    description = models.TextField()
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
    resolved_at = models.DateTimeField(null=True, blank=True) # New field for resolution time
    
    issue_description = models.TextField(null=True, blank=True)
    solution = models.TextField(null=True, blank=True)
    signoff_attachment = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# Notification Model
class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    content = models.TextField()
    url = models.URLField(blank=True)
    target_id = models.IntegerField(null=True, blank=True)  # New field to store the ID of the target object
    target_type = models.CharField(max_length=50, null=True, blank=True) # New field to store the type of the target object (e.g., 'employee')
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
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True) # Added recipient field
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
    comments_public_by_default = models.BooleanField(default=True) # New field for default comment visibility

    # Users & Authentication Settings
    password_min_length = models.IntegerField(default=8)
    account_lockout_attempts = models.IntegerField(default=5)
    account_lockout_duration_minutes = models.IntegerField(default=15) # New field for lockout duration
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
    smtp_use_tls = models.BooleanField(default=True) # New field for TLS
    smtp_use_ssl = models.BooleanField(default=False) # New field for SSL
    email_templates_path = models.CharField(max_length=255, blank=True, null=True)
    notification_preferences_enabled = models.BooleanField(default=True)
    global_notification_method = models.CharField(max_length=30, choices=[('email', 'Email'), ('email_and_messages', 'Email & Messages'), ('email_and_notifications', 'Email & Notifications'), ('in_app', 'In-App'), ('messages', 'Messages')], default='email')
    send_new_user_welcome_email = models.BooleanField(default=True) # New field for new user notification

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
    is_public = models.BooleanField(default=True) # Added field for public/private comments
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies') # New field for nested comments
    is_pinned = models.BooleanField(default=False) # New field for pinning comments
    bookmarked_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='bookmarked_comments', blank=True)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_comments', blank=True)
    likes_count = models.IntegerField(default=0) # Added to match database schema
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
