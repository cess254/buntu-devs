from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from core.models import SystemSetting, User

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
            'date_format', 'language', 'maintenance_mode', 'working_hours_start',
            'working_hours_end'
        ]
        widgets = {
            'system_name': forms.TextInput(attrs={'class': 'form-control'}),
            'system_logo': forms.FileInput(attrs={'class': 'form-control-file'}),
            'default_theme': forms.Select(attrs={'class': 'form-control'}),
            'timezone': forms.Select(attrs={'class': 'form-control'}),
            'date_format': forms.TextInput(attrs={'class': 'form-control'}),
            'language': forms.Select(attrs={'class': 'form-control'}),
            'maintenance_mode': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'working_hours_start': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'working_hours_end': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }
        labels = {
            'system_name': 'System Name/Title',
            'system_logo': 'System Logo',
            'default_theme': 'Default Theme',
            'timezone': 'Timezone',
            'date_format': 'Date Format',
            'language': 'Language',
            'maintenance_mode': 'Maintenance Mode',
            'working_hours_start': 'Working Hours Start',
            'working_hours_end': 'Working Hours End',
        }

class TicketConfigurationForm(forms.Form):
    default_priority_new_tickets = forms.ChoiceField(
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Default Priority for New Tickets"
    )
    default_status_new_tickets = forms.ChoiceField(
        choices=[('open', 'Open'), ('pending', 'Pending'), ('closed', 'Closed')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Default Status for New Tickets"
    )
    ticket_auto_assignment_rules = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label="Ticket Auto-Assignment Rules",
        required=False
    )
    sla_management_enabled = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="SLA Management Enabled"
    )
    custom_ticket_fields = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label="Custom Ticket Fields (JSON)",
        required=False
    )
    ticket_status_workflow = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label="Ticket Status Workflow (JSON)",
        required=False
    )
    attachment_settings = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Attachment Settings (e.g., max size, allowed types)",
        required=False
    )

class UsersAuthenticationForm(forms.Form):
    password_min_length = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label="Password Minimum Length"
    )
    account_lockout_attempts = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label="Account Lockout Attempts"
    )
    session_timeout_minutes = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label="Session Timeout (minutes)"
    )
    two_factor_authentication_enabled = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Two-Factor Authentication (2FA) Enabled"
    )
    new_user_default_role = forms.ChoiceField(
        choices=[('client', 'Client'), ('employee', 'Employee')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="New User Default Role"
    )
    user_status_management_enabled = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="User Status Management Enabled"
    )

class NotificationsEmailsForm(forms.Form):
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

class DashboardReportsForm(forms.Form):
    reporting_periods_options = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Reporting Periods Options (e.g., 'daily,weekly,monthly')",
        required=False
    )
    dashboard_customization_enabled = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Dashboard Customization Enabled"
    )

class IntegrationsForm(forms.Form):
    google_api_key = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Google API Key",
        required=False
    )
    other_integrations_config = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        label="Other Integrations Configuration (JSON)",
        required=False
    )
