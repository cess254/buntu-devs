from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from core.models import SystemSetting, User, TicketConfigurationProfile
from django.forms import widgets

class ChangePasswordForm(PasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label="Current Password")
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label="New Password")
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label="Confirm New Password")

    class Meta:
        fields = ['old_password', 'new_password1', 'new_password2']

class SystemSettingsForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            'system_name', 'system_logo', 'default_theme', 'timezone',
            'date_format', 'maintenance_mode'
        ]
        widgets = {
            'system_name': forms.TextInput(attrs={'class': 'form-control'}),
            'system_logo': forms.FileInput(attrs={'class': 'form-control-file'}),
            'default_theme': forms.Select(attrs={'class': 'form-control'}),
            'timezone': forms.Select(attrs={'class': 'form-control'}, choices=[
                ('UTC', 'UTC'),
                ('America/New_York', 'America/New_York'),
                ('Europe/London', 'Europe/London'),
                ('Asia/Tokyo', 'Asia/Tokyo'),
                ('Africa/Nairobi', 'Africa/Nairobi'),
            ]),
            'date_format': forms.Select(attrs={'class': 'form-control'}, choices=SystemSetting.DATE_FORMAT_CHOICES),
            'maintenance_mode': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'system_name': 'System Name/Title',
            'system_logo': 'System Logo',
            'default_theme': 'Default Theme',
            'timezone': 'Timezone',
            'date_format': 'Date Format',
            'maintenance_mode': 'Maintenance Mode',
        }

class TicketConfigurationForm(forms.ModelForm):
    class Meta:
        model = TicketConfigurationProfile
        fields = [
            'name', 'default_priority', 'default_status',
            'auto_assignment_rules', 'automatic_reassignment_settings',
            'pending_color', 'pending_approval_color', 'completed_color', 'rejected_color',
            'high_priority_color', 'medium_priority_color', 'low_priority_color'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'default_priority': forms.Select(attrs={'class': 'form-control'}),
            'default_status': forms.Select(attrs={'class': 'form-control'}),
            'auto_assignment_rules': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'automatic_reassignment_settings': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'pending_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'pending_approval_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'completed_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'rejected_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'high_priority_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'medium_priority_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'low_priority_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }
        labels = {
            'name': 'Configuration Profile Name',
            'default_priority': 'Default Priority for New Tickets',
            'default_status': 'Default Status for New Tickets',
            'auto_assignment_rules': 'Ticket Auto-Assignment Rules',
            'automatic_reassignment_settings': 'Automatic Reassignment Settings',
            'pending_color': 'Pending Status Color',
            'pending_approval_color': 'Pending Approval Status Color',
            'completed_color': 'Completed Status Color',
            'rejected_color': 'Rejected Status Color',
            'high_priority_color': 'High Priority Color',
            'medium_priority_color': 'Medium Priority Color',
            'low_priority_color': 'Low Priority Color',
        }

class UsersAuthenticationForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            'password_min_length', 'account_lockout_attempts',
            'session_timeout_minutes', 'two_factor_authentication_enabled',
            'new_user_default_role', 'user_status_management_enabled'
        ]
        widgets = {
            'password_min_length': forms.NumberInput(attrs={'class': 'form-control'}),
            'account_lockout_attempts': forms.NumberInput(attrs={'class': 'form-control'}),
            'session_timeout_minutes': forms.NumberInput(attrs={'class': 'form-control'}),
            'two_factor_authentication_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'new_user_default_role': forms.Select(attrs={'class': 'form-control'}),
            'user_status_management_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'password_min_length': 'Password Minimum Length',
            'account_lockout_attempts': 'Account Lockout Attempts',
            'session_timeout_minutes': 'Session Timeout (minutes)',
            'two_factor_authentication_enabled': 'Two-Factor Authentication (2FA) Enabled',
            'new_user_default_role': 'New User Default Role',
            'user_status_management_enabled': 'User Status Management Enabled',
        }

class NotificationsEmailsForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            'default_from_email', 'smtp_host', 'smtp_port', 'smtp_username',
            'smtp_password', 'smtp_use_tls', 'smtp_use_ssl',
            'email_templates_path', 'notification_preferences_enabled',
            'global_notification_method', 'send_new_user_welcome_email'
        ]
        widgets = {
            'default_from_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'e.g., your_email@example.com'}),
            'smtp_host': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., smtp.gmail.com'}),
            'smtp_port': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 587'}),
            'smtp_username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., your_smtp_username'}),
            'smtp_password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'e.g., your_smtp_password'}),
            'smtp_use_tls': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'smtp_use_ssl': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_templates_path': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., emails/'}),
            'notification_preferences_enabled': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'global_notification_method': widgets.RadioSelect(),
            'send_new_user_welcome_email': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'default_from_email': 'Default From Email',
            'smtp_host': 'SMTP Host',
            'smtp_port': 'SMTP Port',
            'smtp_username': 'SMTP Username',
            'smtp_password': 'SMTP Password',
            'smtp_use_tls': 'Use TLS (Recommended for Port 587)',
            'smtp_use_ssl': 'Use SSL (Recommended for Port 465)',
            'email_templates_path': 'Email Templates Path',
            'notification_preferences_enabled': 'User Notification Preferences Enabled',
            'global_notification_method': 'Global Notification Method',
            'send_new_user_welcome_email': 'Send New User Welcome Email',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If an instance exists and has an SMTP password, set a masked initial value
        if self.instance and self.instance.smtp_password:
            self.fields['smtp_password'].initial = '••••••••' # Display masked value
            # Add a custom attribute to the widget to indicate a value is present
            self.fields['smtp_password'].widget.attrs['data-has-value'] = 'true'
        else:
            self.fields['smtp_password'].widget.attrs['data-has-value'] = 'false'

class TicketCommentsForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            'enable_ticket_comments', 'comments_length',
            'mention_clients', 'mention_employees', 'mention_admins',
            'enable_comments_pin', 'enable_comment_bookmarks', 'enable_comment_likes'
        ]
        widgets = {
            'enable_ticket_comments': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'comments_length': forms.NumberInput(attrs={'class': 'form-control'}),
            'mention_clients': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mention_employees': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mention_admins': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'enable_comments_pin': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'enable_comment_bookmarks': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'enable_comment_likes': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'enable_ticket_comments': 'Enable Ticket Comments',
            'comments_length': 'Comments Length',
            'mention_clients': 'Allow Clients to be Mentioned',
            'mention_employees': 'Allow Employees to be Mentioned',
            'mention_admins': 'Allow Admins to be Mentioned',
            'enable_comments_pin': 'Enable Comment Pinning',
            'enable_comment_bookmarks': 'Enable Comment Bookmarks',
            'enable_comment_likes': 'Enable Comment Likes',
        }
