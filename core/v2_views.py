from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse


def _frontend_url(path: str = ""):
    base = settings.FRONTEND_BASE_URL.rstrip("/")
    if not path:
        return base
    return f"{base}/{path.lstrip('/')}"


def frontend_root_redirect(request):
    return redirect(_frontend_url("/"))


def frontend_login_redirect(request):
    return redirect(_frontend_url("/login"))


def login_selector(request):
    return render(
        request,
        "login_hub.html",
        {
            "frontend_login_url": _frontend_url("/login"),
            "backend_login_url": reverse("core:backend_login"),
        },
    )


def legacy_mutation_disabled(request, *args, **kwargs):
    if settings.ENABLE_LEGACY_MUTATIONS:
        return redirect(reverse("core:legacy_login"))

    payload = {
        "error": {
            "code": "legacy_mutation_disabled",
            "message": "Legacy template mutations are disabled. Use /api/v1 endpoints from Next.js.",
            "details": {
                "path": request.path,
                "method": request.method,
            },
        }
    }
    return JsonResponse(payload, status=410)
