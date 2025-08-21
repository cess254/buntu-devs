from django.shortcuts import render, redirect # Import redirect
from django.urls import reverse
from django.utils import timezone
from django.conf import settings
from .models import SystemSetting
from django.contrib.auth import logout # Import logout
import datetime # Import datetime
from django.contrib import messages # Import messages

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

class SessionTimeoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            try:
                system_settings = SystemSetting.objects.first()
                session_timeout_minutes = system_settings.session_timeout_minutes if system_settings else 30
                
                # Convert minutes to seconds for SESSION_COOKIE_AGE
                settings.SESSION_COOKIE_AGE = session_timeout_minutes * 60

                # Check if last activity is beyond the timeout
                last_activity = request.session.get('last_activity')
                if last_activity:
                    # Ensure last_activity_dt is timezone-aware
                    last_activity_dt = datetime.datetime.fromtimestamp(last_activity, tz=datetime.timezone.utc)
                    if (timezone.now() - last_activity_dt).total_seconds() > settings.SESSION_COOKIE_AGE:
                        # Temporarily comment out logout and redirect for debugging
                        # logout(request)
                        # messages.info(request, "Your session has expired due to inactivity. Please log in again.")
                        # return redirect('login')
                        print("Session would have expired, but logout/redirect is temporarily disabled for debugging.")
                
                # Update last activity on every request
                request.session['last_activity'] = timezone.now().timestamp()
                
            except Exception as e:
                # Log the error but don't prevent the request from proceeding
                print(f"Error in SessionTimeoutMiddleware: {e}")
                pass # Proceed without session timeout if settings are not available or error occurs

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
