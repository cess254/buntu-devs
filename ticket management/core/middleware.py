from django.shortcuts import render
from django.urls import reverse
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
