import datetime
import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.core.cache import cache
from django.http import HttpResponse
from django.http import JsonResponse
from django.shortcuts import redirect
from django.shortcuts import render
from django.utils import timezone

from .models import SystemSetting
from .observability import observe_http_request
from .observability import PrometheusTimer


def _get_cached_system_settings():
    cached = cache.get("system_settings:first")
    if cached is not None:
        return cached
    system_settings = SystemSetting.objects.first()
    cache.set("system_settings:first", system_settings, 60)
    return system_settings


class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        bypass_prefixes = ("/django-admin/", "/static/", "/media/", "/accounts/")
        if request.path.startswith(bypass_prefixes):
            return self.get_response(request)

        try:
            system_settings = _get_cached_system_settings()
            if system_settings and system_settings.maintenance_mode:
                if request.user.is_authenticated and request.user.is_staff:
                    return self.get_response(request)
                return render(request, "maintenance.html", status=503)
        except Exception:
            pass

        return self.get_response(request)


class RequestIDMiddleware:
    """
    Attach a request correlation ID to every request/response for API observability.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        return response


class PrometheusMetricsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        timer = PrometheusTimer()
        response = self.get_response(request)
        observe_http_request(request, response, timer.elapsed())
        return response


class SessionTimeoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and not request.path.startswith("/api/"):
            try:
                timeout_minutes = cache.get("system_settings:session_timeout_minutes")
                if timeout_minutes is None:
                    system_settings = _get_cached_system_settings()
                    timeout_minutes = (
                        system_settings.session_timeout_minutes if system_settings else 30
                    )
                    cache.set("system_settings:session_timeout_minutes", timeout_minutes, 60)

                timeout_seconds = int(timeout_minutes) * 60
                settings.SESSION_COOKIE_AGE = timeout_seconds

                last_activity = request.session.get("last_activity")
                if last_activity:
                    last_activity_dt = datetime.datetime.fromtimestamp(
                        last_activity, tz=datetime.timezone.utc
                    )
                    if (timezone.now() - last_activity_dt).total_seconds() > timeout_seconds:
                        logout(request)
                        messages.info(request, "Your session expired. Please log in again.")
                        return redirect("core:login")

                request.session["last_activity"] = timezone.now().timestamp()
            except Exception:
                pass

        return self.get_response(request)


class SystemSettingsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            system_settings = _get_cached_system_settings()
            if system_settings:
                if system_settings.timezone:
                    timezone.activate(system_settings.timezone)
                else:
                    timezone.deactivate()
                settings.DATE_FORMAT = system_settings.date_format or "Y-m-d"
            else:
                timezone.deactivate()
                settings.DATE_FORMAT = "Y-m-d"
        except Exception:
            timezone.deactivate()
            settings.DATE_FORMAT = "Y-m-d"

        return self.get_response(request)


class SimpleRateLimitMiddleware:
    """
    Global light-weight throttling.
    - Login endpoints: 20 requests/min per IP
    - API endpoints: 120 requests/min per IP
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def _too_many(self, request):
        if request.path.startswith("/api/"):
            return JsonResponse({"detail": "Rate limit exceeded. Try again shortly."}, status=429)
        return HttpResponse("Too many requests. Please slow down.", status=429)

    def __call__(self, request):
        ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
        if not ip:
            ip = request.META.get("REMOTE_ADDR", "unknown")

        is_login_path = request.path.startswith(("/login/", "/accounts/login/"))
        is_api_path = request.path.startswith("/api/")

        if is_login_path:
            key = f"ratelimit:login:{ip}"
            limit = 20
        elif is_api_path:
            key = f"ratelimit:api:{ip}"
            limit = 120
        else:
            return self.get_response(request)

        count = cache.get(key, 0)
        if count >= limit:
            return self._too_many(request)

        cache.set(key, count + 1, 60)
        return self.get_response(request)


class SecurityHeadersMiddleware:
    """
    Adds baseline production security headers.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com; img-src 'self' data: blob:; connect-src 'self' ws: wss:",
        )
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response
