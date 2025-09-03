from django.urls import path
from . import views

app_name = 'adminportal'

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='dashboard'),
    
    path('clients/', views.clients_view, name='clients'),
    path('clients/add/', views.add_client_page, name='add_client'),
    path('clients/add/submit/', views.handle_add_client_submission, name='handle_add_client_submission'),
    path('clients/edit/', views.edit_client, name='edit_client'),
    path('clients/delete/<int:client_id>/', views.delete_client, name='delete_client'),
    path('clients/toggle-status/<int:client_id>/', views.toggle_client_status, name='toggle_client_status'),
    
    path('employees/', views.employees_view, name='employees'),
    path('add-employee/', views.add_employee_page, name='add_employee'),
    path('add-employee/submit/', views.handle_add_employee_submission, name='handle_add_employee_submission'),
    path('delete-employee/<int:employee_id>/', views.delete_employee, name='delete_employee'),
    path('edit-employee/', views.edit_employee, name='edit_employee'),
    path('toggle-employee-status/<int:employee_id>/', views.toggle_employee_status, name='toggle_employee_status'),
    
    path('tickets/', views.tickets_view, name='tickets'),
    path('tickets/review/<int:ticket_id>/', views.review_ticket, name='review_ticket'),
    path('tickets/view/<int:ticket_id>/', views.view_ticket, name='view_ticket'),
    path('tickets/delete/', views.delete_ticket, name='delete_ticket'),
    path('tickets/create/', views.create_ticket_page, name='create_ticket'),
    path('tickets/create/submit/', views.handle_create_ticket_submission, name='handle_create_ticket_submission'),
    path('tickets/approve/<int:ticket_id>/', views.approve_ticket, name='approve_ticket'),
    path('tickets/reject/<int:ticket_id>/', views.reject_ticket, name='reject_ticket'),
    path('tickets/update/', views.update_ticket, name='update_ticket'),
    path('tickets/reassign/', views.reassign_ticket, name='reassign_ticket'),
    path('tickets/assign/', views.assign_ticket, name='assign_ticket'),
    path('tickets/add-comment/', views.add_comment_ajax, name='add_comment_ajax'), # New URL for adding comments/replies via AJAX
    path('tickets/toggle-pin-comment/', views.toggle_pin_comment_ajax, name='toggle_pin_comment_ajax'), # New URL for pinning/unpinning comments via AJAX
    path('comment/<int:comment_id>/pin/', views.toggle_pin_comment_ajax, name='toggle_pin_comment_ajax'),
    path('comment/<int:comment_id>/bookmark/', views.toggle_bookmark_comment, name='toggle_bookmark_comment'),
    path('comment/<int:comment_id>/like/', views.toggle_like_comment, name='toggle_like_comment'),
    
    path('tickets/bulk-delete/', views.bulk_delete_tickets, name='bulk_delete_tickets'),
    path('tickets/bulk-assign/', views.bulk_assign_tickets, name='bulk_assign_tickets'),
    path('tickets/bulk-reassign/', views.bulk_reassign_tickets, name='bulk_reassign_tickets'),
    path('tickets/validate-bulk-action/', views.validate_bulk_action, name='validate_bulk_action'),
    
    path('profile-settings/', views.profile_settings, name='profile_settings'),
    path('settings/', views.settings_view, name='settings'),
    path('settings/ticket-config/set-active/<int:profile_id>/', views.set_active_ticket_profile, name='set_active_ticket_profile'),
    path('settings/ticket-config/delete/<int:profile_id>/', views.delete_ticket_profile, name='delete_ticket_profile'),
    path('settings/test-smtp-connection/', views.test_smtp_connection, name='test_smtp_connection'),
    
    path('search/', views.global_search, name='global_search'),
    path('search-results/', views.global_search_results_view, name='global_search_results'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('messages/', views.messages_view, name='messages'),
    path('mark_all_notifications_read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('mark_all_messages_read/', views.mark_all_messages_read, name='mark_all_messages_read'),
    path('delete_all_notifications/', views.delete_all_notifications, name='delete_all_notifications'),
    path('delete_selected_messages/', views.delete_selected_messages, name='delete_selected_messages'),
    path('compose_message/', views.compose_message, name='compose_message'),
    path('message_thread/<int:thread_id>/', views.message_thread, name='message_thread'),
    path('mark_notification_read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('mark_notification_read_ajax/<int:notification_id>/', views.mark_notification_read_ajax, name='mark_notification_read_ajax'),
    path('delete_notification/<int:notification_id>/', views.delete_notification, name='delete_notification'),
    path('comments/', views.comments_view, name='comments'), # New comments page
    path('comments/search_suggestions/', views.comment_search_suggestions, name='comment_search_suggestions'),
    path('get-users-json/', views.get_users_json, name='get_users_json'),
    path('get-mentionable-users-json/', views.get_mentionable_users_json, name='get_mentionable_users_json'),
    path('share-comment/<int:comment_id>/', views.share_comment, name='share_comment'),
    path('comments/bulk-delete/', views.bulk_delete_comments, name='bulk_delete_comments'),
    path('comments/bulk-pin/', views.bulk_pin_comments, name='bulk_pin_comments'),
    path('comments/bulk-unpin/', views.bulk_unpin_comments, name='bulk_unpin_comments'),
    path('comments/<int:comment_id>/delete/', views.delete_comment_ajax, name='delete_comment_ajax'),
    
    # Reports URLs
    path('reports/overview/', views.reports_overview, name='reports_overview'),
    path('reports/users/', views.reports_users, name='reports_users'),
    path('reports/tickets/', views.reports_tickets, name='reports_tickets'),
    path('reports/clients/', views.reports_clients, name='reports_clients'),
    path('reports/users/download/', views.download_user_report, name='download_user_report'),
    path('reports/overview/download/', views.download_overview_report, name='download_overview_report'),
    path('reports/tickets/download/', views.download_ticket_report, name='download_ticket_report'),
]
