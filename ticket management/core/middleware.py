from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.conf import settings
from .models import SystemSetting

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Allow access to admin and static files even in maintenance mode
        if request.path.startswith(reverse('admin:index')) or request.path.startswith('/static/'):
            return self.get_response(request)

        try:
            system_settings = SystemSetting.objects.first()
            if system_settings and system_settings.maintenance_mode:
                # Allow authenticated staff/admin users to bypass maintenance mode
                if request.user.is_authenticated and request.user.is_staff:
                    return self.get_response(request)
                return render(request, 'maintenance.html', status=503)
        except Exception:
            # If SystemSetting table doesn't exist yet (e.g., during initial migrations)
            # or any other error, just proceed normally.
            pass

        response = self.get_response(request)
        return response

class SystemSettingsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            system_settings = SystemSetting.objects.first()
            if system_settings:
                # Activate timezone
                if system_settings.timezone:
                    timezone.activate(system_settings.timezone)
                else:
                    timezone.deactivate()

                # Set date format for the current request
                if system_settings.date_format:
                    settings.DATE_FORMAT = system_settings.date_format
                else:
                    # Reset to default if no setting is found
                    settings.DATE_FORMAT = 'Y-m-d' # Or whatever your default is in settings.py
            else:
                timezone.deactivate()
                settings.DATE_FORMAT = 'Y-m-d' # Ensure default if no SystemSetting exists
        except Exception:
            # Handle cases where SystemSetting table might not exist yet (e.g., during initial migrations)
            timezone.deactivate()
            settings.DATE_FORMAT = 'Y-m-d' # Ensure default if error occurs

        response = self.get_response(request)
        return response
