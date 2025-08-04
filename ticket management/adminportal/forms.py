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

class TicketCommentsForm(forms.Form):
    enable_ticket_comments = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Enable Ticket Comments"
    )
    public_comments_interaction = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Public Comments Interaction"
    )
    private_comments_interaction = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Private Comments Interaction"
    )
    admin_can_comment = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Admin Can Comment"
    )
    employee_can_comment = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Employee Can Comment"
    )
    client_can_comment = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label="Client Can Comment"
    )
    comments_length = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label="Comments Length",
        required=False,
        min_value=1,
        initial=500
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
