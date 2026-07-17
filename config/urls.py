# config/urls.py

from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from core.views import CustomPasswordResetView
from core.observability import metrics_view
from django.views.generic import RedirectView


urlpatterns = []

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


urlpatterns += [
    path('metrics/', metrics_view, name='metrics'),
    path('', include(('core.urls', 'core'), namespace='core')),
    path('api/v1/', include('core.api_urls')),
    path('django-admin/', admin.site.urls),
    path('Django-Admin/', RedirectView.as_view(url='/django-admin/', permanent=False)),
    path('admin/', include(('adminportal.urls', 'adminportal'), namespace='adminportal')),
    path('employee/', include(('employeeportal.urls', 'employeeportal'), namespace='employeeportal')),
    # Legacy URL support for old bookmarks/docs
    path('adminportal/', RedirectView.as_view(url='/admin/dashboard/', permanent=False)),
    re_path(r'^adminportal/(?P<legacy_path>.*)$', RedirectView.as_view(url='/admin/%(legacy_path)s', permanent=False)),
    path('employeeportal/', RedirectView.as_view(url='/employee/dashboard/', permanent=False)),
    re_path(r'^employeeportal/(?P<legacy_path>.*)$', RedirectView.as_view(url='/employee/%(legacy_path)s', permanent=False)),
    path('accounts/password/reset/', CustomPasswordResetView.as_view(), name='account_reset_password'),
    path('accounts/', include('allauth.urls')),
]
