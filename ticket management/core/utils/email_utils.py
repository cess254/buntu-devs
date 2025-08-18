# core/utils/email_utils.py

from django.core.mail import send_mail, get_connection
from core.models import SystemSetting

def send_notification_email(subject, message, recipient_list):
    system_settings = SystemSetting.objects.first()
    if not system_settings:
        # Handle case where no system settings are configured
        print("Error: System settings not found. Cannot send email.")
        return

    try:
        connection_params = {
            'host': system_settings.smtp_host,
            'port': system_settings.smtp_port,
            'use_tls': system_settings.smtp_use_tls,
            'use_ssl': system_settings.smtp_use_ssl,
        }
        # Only add username and password if they are provided
        if system_settings.smtp_username and system_settings.smtp_password:
            connection_params['username'] = system_settings.smtp_username
            connection_params['password'] = system_settings.smtp_password

        with get_connection(**connection_params) as connection:
            send_mail(
                subject,
                message,
                system_settings.default_from_email,  # Use default_from_email from SystemSetting
                recipient_list,
                fail_silently=False,
                connection=connection,
            )
    except Exception as e:
        print(f"Error sending email: {e}")
        # Optionally log the error or raise it further
        raise
