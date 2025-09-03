from .models import Notification, Message, MessageThread, Ticket, SystemSetting, TicketConfigurationProfile

def header_data(request):
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
    system_settings = SystemSetting.objects.first()
    if system_settings:
        system_settings.refresh_from_db() # Ensure the latest data is loaded
    system_name = system_settings.system_name if system_settings else "Ticket Management System"
    system_logo_url = system_settings.system_logo.url if system_settings and system_settings.system_logo else None
    date_format = system_settings.date_format if system_settings else "d/m/Y" # Default date format

    if request.user.is_authenticated:
        notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:5]
        unread_notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
        unread_notification_count = unread_notifications.count()
        threads = MessageThread.objects.filter(participants=request.user)
        unread_messages = Message.objects.filter(thread__in=threads, is_read=False).exclude(sender=request.user)
        unread_message_count = unread_messages.count()
        messages = unread_messages.order_by('-created_at')[:5] # Use unread_messages for header dropdown
        
        # Ticket counts for sidebar
        user_tickets = Ticket.objects.filter(technician=request.user)
        total_tickets = user_tickets.count()
        open_tickets = user_tickets.filter(status='pending').count()
        my_tickets = user_tickets.count()  # Same as total since we're filtering by technician
        closed_tickets = user_tickets.filter(status='completed').count()
        
        # Overdue tickets
        from django.utils import timezone
        overdue_tickets = user_tickets.filter(
            deadline__lt=timezone.now().date(), 
            status__in=['pending', 'in_progress']
        ).count()
        
    else:
        notifications = []
        unread_notifications = []
        unread_notification_count = 0
        messages = []
        unread_message_count = 0 # Initialize unread_message_count
        total_tickets = 0
        open_tickets = 0
        my_tickets = 0
        closed_tickets = 0
        overdue_tickets = 0

    return {
        'system_name': system_name, # Add system_name to context
        'system_logo_url': system_logo_url, # Add system_logo_url to context
        'date_format': date_format, # Add date_format to context
        'header_notifications': notifications,
        'header_unread_notifications': unread_notifications,
        'header_unread_count': unread_notification_count, # Renamed for clarity
        'header_messages': messages,
        'unread_message_count': unread_message_count, # Added unread message count
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'my_tickets': my_tickets,
        'closed_tickets': closed_tickets,
        'overdue_tickets': overdue_tickets,
        'active_ticket_profile': active_ticket_profile,
        'system_settings': system_settings, # Add system_settings to context
    }
