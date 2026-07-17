from django.urls import path
from . import views
from core import v2_views

app_name = 'adminportal'

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='dashboard'),
    
    path('clients/', views.clients_view, name='clients'),
    path('clients/add/', v2_views.legacy_mutation_disabled, name='add_client'),
    path('clients/add/submit/', v2_views.legacy_mutation_disabled, name='handle_add_client_submission'),
    path('clients/edit/', v2_views.legacy_mutation_disabled, name='edit_client'),
    path('clients/delete/<int:client_id>/', v2_views.legacy_mutation_disabled, name='delete_client'),
    path('clients/toggle-status/<int:client_id>/', v2_views.legacy_mutation_disabled, name='toggle_client_status'),
    
    path('employees/', views.employees_view, name='employees'),
    path('add-employee/', v2_views.legacy_mutation_disabled, name='add_employee'),
    path('add-employee/submit/', v2_views.legacy_mutation_disabled, name='handle_add_employee_submission'),
    path('delete-employee/<int:employee_id>/', v2_views.legacy_mutation_disabled, name='delete_employee'),
    path('edit-employee/', v2_views.legacy_mutation_disabled, name='edit_employee'),
    path('toggle-employee-status/<int:employee_id>/', v2_views.legacy_mutation_disabled, name='toggle_employee_status'),
    
    path('tickets/', views.tickets_view, name='tickets'),
    path('tickets/review/<int:ticket_id>/', views.review_ticket, name='review_ticket'),
    path('tickets/view/<int:ticket_id>/', views.view_ticket, name='view_ticket'),
    path('tickets/delete/', v2_views.legacy_mutation_disabled, name='delete_ticket'),
    path('tickets/create/', v2_views.legacy_mutation_disabled, name='create_ticket'),
    path('tickets/create/submit/', v2_views.legacy_mutation_disabled, name='handle_create_ticket_submission'),
    path('tickets/approve/<int:ticket_id>/', v2_views.legacy_mutation_disabled, name='approve_ticket'),
    path('tickets/reject/<int:ticket_id>/', v2_views.legacy_mutation_disabled, name='reject_ticket'),
    path('tickets/update/', v2_views.legacy_mutation_disabled, name='update_ticket'),
    path('tickets/reassign/', v2_views.legacy_mutation_disabled, name='reassign_ticket'),
    path('tickets/assign/', v2_views.legacy_mutation_disabled, name='assign_ticket'),
    path('tickets/add-comment/', v2_views.legacy_mutation_disabled, name='add_comment_ajax'), 
    path('tickets/toggle-pin-comment/', v2_views.legacy_mutation_disabled, name='toggle_pin_comment_ajax'),
    path('comment/<int:comment_id>/pin/', v2_views.legacy_mutation_disabled, name='toggle_pin_comment_ajax'),
    path('comment/<int:comment_id>/bookmark/', v2_views.legacy_mutation_disabled, name='toggle_bookmark_comment'),
    path('comment/<int:comment_id>/like/', v2_views.legacy_mutation_disabled, name='toggle_like_comment'),
    
    path('tickets/bulk-delete/', v2_views.legacy_mutation_disabled, name='bulk_delete_tickets'),
    path('tickets/bulk-assign/', v2_views.legacy_mutation_disabled, name='bulk_assign_tickets'),
    path('tickets/bulk-reassign/', v2_views.legacy_mutation_disabled, name='bulk_reassign_tickets'),
    path('tickets/validate-bulk-action/', views.validate_bulk_action, name='validate_bulk_action'),
    
    path('profile-settings/', views.profile_settings, name='profile_settings'),
    path('settings/', views.settings_view, name='settings'),
    path('settings/ticket-config/set-active/<int:profile_id>/', v2_views.legacy_mutation_disabled, name='set_active_ticket_profile'),
    path('settings/ticket-config/delete/<int:profile_id>/', v2_views.legacy_mutation_disabled, name='delete_ticket_profile'),
    path('settings/test-smtp-connection/', v2_views.legacy_mutation_disabled, name='test_smtp_connection'),
    
    path('search/', views.global_search, name='global_search'),
    path('search-results/', views.global_search_results_view, name='global_search_results'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('messages/', views.messages_view, name='messages'),
    path('mark_all_notifications_read/', v2_views.legacy_mutation_disabled, name='mark_all_notifications_read'),
    path('mark_all_messages_read/', v2_views.legacy_mutation_disabled, name='mark_all_messages_read'),
    path('delete_all_notifications/', v2_views.legacy_mutation_disabled, name='delete_all_notifications'),
    path('delete_selected_messages/', v2_views.legacy_mutation_disabled, name='delete_selected_messages'),
    path('compose_message/', v2_views.legacy_mutation_disabled, name='compose_message'),
    path('message_thread/<int:thread_id>/', views.message_thread, name='message_thread'),
    path('mark_notification_read/<int:notification_id>/', v2_views.legacy_mutation_disabled, name='mark_notification_read'),
    path('mark_notification_read_ajax/<int:notification_id>/', v2_views.legacy_mutation_disabled, name='mark_notification_read_ajax'),
    path('delete_notification/<int:notification_id>/', v2_views.legacy_mutation_disabled, name='delete_notification'),
    path('comments/', views.comments_view, name='comments'), # New comments page
    path('comments/search_suggestions/', views.comment_search_suggestions, name='comment_search_suggestions'),
    path('get-users-json/', views.get_users_json, name='get_users_json'),
    path('get-mentionable-users-json/', views.get_mentionable_users_json, name='get_mentionable_users_json'),
    path('share-comment/<int:comment_id>/', v2_views.legacy_mutation_disabled, name='share_comment'),
    path('comments/bulk-delete/', v2_views.legacy_mutation_disabled, name='bulk_delete_comments'),
    path('comments/bulk-pin/', v2_views.legacy_mutation_disabled, name='bulk_pin_comments'),
    path('comments/bulk-unpin/', v2_views.legacy_mutation_disabled, name='bulk_unpin_comments'),
    path('comments/<int:comment_id>/delete/', v2_views.legacy_mutation_disabled, name='delete_comment_ajax'),
    
    # Reports URLs
    path('reports/overview/', views.reports_overview, name='reports_overview'),
    path('reports/users/', views.reports_users, name='reports_users'),
    path('reports/tickets/', views.reports_tickets, name='reports_tickets'),
    path('reports/clients/', views.reports_clients, name='reports_clients'),
    path('reports/users/download/', views.download_user_report, name='download_user_report'),
    path('reports/overview/download/', views.download_overview_report, name='download_overview_report'),
    path('reports/tickets/download/', views.download_ticket_report, name='download_ticket_report'),
]
