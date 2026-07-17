app_name = 'employeeportal'



from django.urls import path
from . import views
from core import v2_views

urlpatterns = [
    path('dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('clients/', views.employee_clients, name='employee_clients'),
    path('tickets/', views.employee_tickets, name='employee_tickets'),
    path('tickets/create/', v2_views.legacy_mutation_disabled, name='employee_create_ticket'),
    path('ticket/<int:pk>/json/', views.ticket_detail_json, name='ticket_detail_json'),
    path('ticket/<int:pk>/', views.ticket_detail_page, name='ticket_detail_page'),
    path('ticket/complete/', v2_views.legacy_mutation_disabled, name='complete_ticket'),
    path('comments/<int:pk>/toggle_like/', v2_views.legacy_mutation_disabled, name='toggle_like_comment'),
    path('comments/<int:pk>/toggle_bookmark/', v2_views.legacy_mutation_disabled, name='toggle_bookmark_comment'),
    path('comments/<int:pk>/pin/', v2_views.legacy_mutation_disabled, name='pin_comment'),
    path('comments/<int:pk>/unpin/', v2_views.legacy_mutation_disabled, name='unpin_comment'),
    path('notifications/', views.notifications_view, name='employee_notifications'),
    path('messages/', views.messages_view, name='employee_messages'),
    path('profile/', views.profile_view, name='profile'),
    path('settings/email/', v2_views.legacy_mutation_disabled, name='email_settings'),
    path('settings/', v2_views.legacy_mutation_disabled, name='settings'),
    path('global-search/', views.global_search_results, name='global_search_results'),
    path('notifications/mark-read/<int:pk>/', v2_views.legacy_mutation_disabled, name='mark_notification_read'),
    path('notifications/mark-all-read/', v2_views.legacy_mutation_disabled, name='mark_all_notifications_read'),
    path('notifications/delete-all/', v2_views.legacy_mutation_disabled, name='delete_all_notifications'),
    path('messages/mark-all-read/', v2_views.legacy_mutation_disabled, name='mark_all_messages_read'),
    path('messages/delete-all/', v2_views.legacy_mutation_disabled, name='delete_all_messages'),
    path('messages/delete/<int:pk>/', v2_views.legacy_mutation_disabled, name='delete_message'),
    path('messages/compose/', v2_views.legacy_mutation_disabled, name='compose_message'),
    path('export-data-pdf/', views.export_data_pdf, name='export_data_pdf'),
    path('deactivate-account/', v2_views.legacy_mutation_disabled, name='deactivate_account'),
]
