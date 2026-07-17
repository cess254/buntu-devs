from django.urls import path

from . import api_views

urlpatterns = [
    path("health/", api_views.api_health, name="api_health"),
    path("auth/login/", api_views.auth_login, name="api_auth_login"),
    path("auth/refresh/", api_views.auth_refresh, name="api_auth_refresh"),
    path("auth/logout/", api_views.auth_logout, name="api_auth_logout"),
    path("users/me/", api_views.api_users_me, name="api_users_me"),
    path("users/change-password/", api_views.api_users_change_password, name="api_users_change_password"),
    path("users/settings/", api_views.api_user_settings, name="api_user_settings"),
    path("notifications/", api_views.api_notifications, name="api_notifications"),
    path("notifications/preferences/", api_views.api_notification_preferences, name="api_notification_preferences"),
    path("notifications/<int:notification_id>/read/", api_views.api_notification_mark_read, name="api_notification_mark_read"),
    path("notifications/mark-all-read/", api_views.api_notifications_mark_all_read, name="api_notifications_mark_all_read"),
    path("notifications/<int:notification_id>/", api_views.api_notification_delete, name="api_notification_delete"),
    path("messages/", api_views.api_messages, name="api_messages"),
    path("messages/mark-all-read/", api_views.api_messages_mark_all_read, name="api_messages_mark_all_read"),
    path("messages/<int:message_id>/", api_views.api_message_delete, name="api_message_delete"),
    path("tickets/", api_views.api_tickets, name="api_tickets"),
    path("tickets/<int:ticket_id>/", api_views.api_ticket_update, name="api_ticket_update"),
    path("tickets/<int:ticket_id>/comments/", api_views.api_ticket_comment, name="api_ticket_comment"),
    path("tickets/<int:ticket_id>/transition/", api_views.api_ticket_transition, name="api_ticket_transition"),
    path("automations/", api_views.api_automations, name="api_automations"),
    path("sla/policies/", api_views.api_sla_policies, name="api_sla_policies"),
    path("analytics/sla/", api_views.api_analytics_sla, name="api_analytics_sla"),
    path("webhooks/", api_views.api_webhooks, name="api_webhooks"),
    path("webhooks/deliveries/", api_views.api_webhook_deliveries, name="api_webhook_deliveries"),
    path("webhooks/<int:webhook_id>/dispatch-test/", api_views.api_webhook_dispatch_test, name="api_webhook_dispatch_test"),
    path("permissions/", api_views.api_permissions, name="api_permissions"),
    path("notifications/delete-all/", api_views.api_notifications_delete_all, name="api_notifications_delete_all"),
    path("messages/delete-all/", api_views.api_messages_delete_all, name="api_messages_delete_all"),
]
