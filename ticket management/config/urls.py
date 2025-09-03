# config/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import CustomPasswordResetView

# Start with an empty list for static/media patterns
urlpatterns = []

# If in DEBUG mode, add the static and media patterns FIRST.
# This is the key change.
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Now, add your application's URL patterns AFTER the static ones.
urlpatterns += [
    path('', include(('core.urls', 'core'), namespace='core')),
    path('django-admin/', admin.site.urls),
    path('admin/', include(('adminportal.urls', 'adminportal'), namespace='adminportal')),
    path('employee/', include(('employeeportal.urls', 'employeeportal'), namespace='employeeportal')),
    path('accounts/password/reset/', CustomPasswordResetView.as_view(), name='account_reset_password'),
    path('accounts/', include('allauth.urls')),
]