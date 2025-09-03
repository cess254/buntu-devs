from django.core.mail.backends.smtp import EmailBackend
from core.models import SystemSetting
from django.conf import settings

class DynamicEmailBackend(EmailBackend):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_email_settings()

    def update_email_settings(self):
        try:
            system_settings = SystemSetting.objects.first()
            if system_settings:
                self.host = system_settings.smtp_host
                self.port = system_settings.smtp_port
                self.username = system_settings.smtp_username
                self.password = system_settings.smtp_password
                self.use_tls = system_settings.smtp_use_tls
                self.use_ssl = system_settings.smtp_use_ssl
                self.fail_silently = False # Set to False to raise exceptions for debugging
            else:
                # Fallback to default settings if no SystemSetting exists
                self.host = settings.EMAIL_HOST
                self.port = settings.EMAIL_PORT
                self.username = settings.EMAIL_HOST_USER
                self.password = settings.EMAIL_HOST_PASSWORD
                self.use_tls = settings.EMAIL_USE_TLS
                self.use_ssl = settings.EMAIL_USE_SSL
                self.fail_silently = False

        except Exception as e:
            # Log the error but proceed with default settings
            print(f"Error loading SystemSetting for email backend: {e}")
            self.host = settings.EMAIL_HOST
            self.port = settings.EMAIL_PORT
            self.username = settings.EMAIL_HOST_USER
            self.password = settings.EMAIL_HOST_PASSWORD
            self.use_tls = settings.EMAIL_USE_TLS
            self.use_ssl = settings.EMAIL_USE_SSL
            self.fail_silently = False

    def send_messages(self, email_messages):
        # Re-fetch settings before sending in case they changed
        self.update_email_settings()
        return super().send_messages(email_messages)
