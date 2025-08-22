app_name = 'employeeportal'



from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('clients/', views.employee_clients, name='employee_clients'),
    path('tickets/', views.employee_tickets, name='employee_tickets'),
    path('tickets/create/', views.employee_create_ticket, name='employee_create_ticket'),
    path('ticket/<int:pk>/json/', views.ticket_detail_json, name='ticket_detail_json'),
    path('ticket/<int:pk>/', views.ticket_detail_page, name='ticket_detail_page'),
    path('ticket/complete/', views.complete_ticket, name='complete_ticket'),
    path('comments/<int:pk>/toggle_like/', views.toggle_like_comment, name='toggle_like_comment'),
    path('comments/<int:pk>/toggle_bookmark/', views.toggle_bookmark_comment, name='toggle_bookmark_comment'),
    path('comments/<int:pk>/pin/', views.pin_comment, name='pin_comment'),
    path('comments/<int:pk>/unpin/', views.unpin_comment, name='unpin_comment'),
    path('notifications/', views.notifications_view, name='employee_notifications'),
    path('messages/', views.messages_view, name='employee_messages'),
    path('profile/', views.profile_view, name='profile'),
    path('settings/email/', views.email_notification_settings, name='email_settings'),
    path('settings/', views.settings_view, name='settings'),
    path('global-search/', views.global_search_results, name='global_search_results'),
    path('notifications/mark-read/<int:pk>/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('notifications/delete-all/', views.delete_all_notifications, name='delete_all_notifications'),
    path('messages/mark-all-read/', views.mark_all_messages_read, name='mark_all_messages_read'),
    path('messages/delete-all/', views.delete_all_messages, name='delete_all_messages'),
    path('messages/delete/<int:pk>/', views.delete_message, name='delete_message'),
    path('messages/compose/', views.compose_message, name='compose_message'),
    path('export-data-pdf/', views.export_data_pdf, name='export_data_pdf'),
    path('deactivate-account/', views.deactivate_account, name='deactivate_account'),
]
