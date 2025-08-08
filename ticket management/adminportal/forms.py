from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from core.models import SystemSetting, User, TicketConfigurationProfile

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
            'auto_assignment_rules', 'automatic_reassignment_settings', 'is_active',
            'pending_color', 'pending_approval_color', 'completed_color', 'rejected_color'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'default_priority': forms.Select(attrs={'class': 'form-control'}),
            'default_status': forms.Select(attrs={'class': 'form-control'}),
            'auto_assignment_rules': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'automatic_reassignment_settings': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'pending_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'pending_approval_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'completed_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'rejected_color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
        }
        labels = {
            'name': 'Configuration Profile Name',
            'default_priority': 'Default Priority for New Tickets',
            'default_status': 'Default Status for New Tickets',
            'auto_assignment_rules': 'Ticket Auto-Assignment Rules',
            'automatic_reassignment_settings': 'Automatic Reassignment Settings',
            'is_active': 'Set as Active Profile',
            'pending_color': 'Pending Status Color',
            'pending_approval_color': 'Pending Approval Status Color',
            'completed_color': 'Completed Status Color',
            'rejected_color': 'Rejected Status Color',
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

class NotificationsEmailsForm(forms.Form): # This form will remain a forms.Form as its fields are not directly tied to SystemSetting model
    default_from_email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        label="Default From Email"
    )
    smtp_host = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="SMTP Host",
        required=False
    )
    smtp_port = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label="SMTP Port",
        required=False
    )
    smtp_username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="SMTP Username",
        required=False
    )
    smtp_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label="SMTP Password",
        required=False
    )
    email_templates_path = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Email Templates Path",
        required=False
    )
    notification_preferences_enabled = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="User Notification Preferences Enabled"
    )
    global_notification_method = forms.ChoiceField(
        choices=[('email', 'Email'), ('sms', 'SMS'), ('in_app', 'In-App')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Global Notification Method"
    )

class TicketCommentsForm(forms.ModelForm):
    class Meta:
        model = SystemSetting
        fields = [
            'enable_ticket_comments', 'comments_length',
            'mention_clients', 'mention_employees', 'mention_admins'
        ]
        widgets = {
            'enable_ticket_comments': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'comments_length': forms.NumberInput(attrs={'class': 'form-control'}),
            'mention_clients': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mention_employees': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'mention_admins': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'enable_ticket_comments': 'Enable Ticket Comments',
            'comments_length': 'Comments Length',
            'mention_clients': 'Allow Clients to be Mentioned',
            'mention_employees': 'Allow Employees to be Mentioned',
            'mention_admins': 'Allow Admins to be Mentioned',
        }
