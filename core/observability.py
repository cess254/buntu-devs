import time

from django.http import HttpResponse

try:
    from prometheus_client import CONTENT_TYPE_LATEST
    from prometheus_client import Counter
    from prometheus_client import Histogram
    from prometheus_client import generate_latest
except Exception:
    CONTENT_TYPE_LATEST = "text/plain; version=0.0.4; charset=utf-8"

    class _NoopMetric:
        def labels(self, **_kwargs):
            return self

        def inc(self, *_args, **_kwargs):
            return None

        def observe(self, *_args, **_kwargs):
            return None

    def Counter(*_args, **_kwargs):  # type: ignore
        return _NoopMetric()

    def Histogram(*_args, **_kwargs):  # type: ignore
        return _NoopMetric()

    def generate_latest():  # type: ignore
        return b""


HTTP_REQUEST_TOTAL = Counter(
    "helpdesk_http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
HTTP_REQUEST_LATENCY_SECONDS = Histogram(
    "helpdesk_http_request_latency_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.01, 0.05, 0.1, 0.2, 0.5, 1, 2, 5),
)
HTTP_REQUEST_ERRORS_TOTAL = Counter(
    "helpdesk_http_request_errors_total",
    "Total HTTP errors",
    ["method", "path", "status"],
)
CELERY_TASK_TOTAL = Counter(
    "helpdesk_celery_task_total",
    "Total celery task outcomes",
    ["task_name", "status"],
)


def normalized_path(path):
    if path.startswith("/api/"):
        return "/api"
    if path.startswith("/django-admin/"):
        return "/django-admin"
    if path.startswith("/admin/"):
        return "/admin"
    if path.startswith("/employee/"):
        return "/employee"
    return path or "/"


def observe_http_request(request, response, elapsed_seconds):
    path = normalized_path(getattr(request, "path", "/"))
    method = getattr(request, "method", "GET")
    status_code = str(getattr(response, "status_code", 500))

    HTTP_REQUEST_TOTAL.labels(method=method, path=path, status=status_code).inc()
    HTTP_REQUEST_LATENCY_SECONDS.labels(method=method, path=path).observe(elapsed_seconds)
    if int(status_code) >= 400:
        HTTP_REQUEST_ERRORS_TOTAL.labels(method=method, path=path, status=status_code).inc()


def record_celery_task(task_name, status):
    CELERY_TASK_TOTAL.labels(task_name=task_name, status=status).inc()


def metrics_view(_request):
    payload = generate_latest()
    return HttpResponse(payload, content_type=CONTENT_TYPE_LATEST)


class PrometheusTimer:
    def __init__(self):
        self.started = time.perf_counter()

    def elapsed(self):
        return max(0.0, time.perf_counter() - self.started)
