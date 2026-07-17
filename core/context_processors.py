from django.core.cache import cache
from django.db.models import Count
from django.utils import timezone

from .models import Message
from .models import MessageThread
from .models import Notification
from .models import SystemSetting
from .models import Ticket
from .models import TicketConfigurationProfile


def _get_system_settings():
    settings_obj = cache.get("system_settings:first")
    if settings_obj is not None:
        return settings_obj
    settings_obj = SystemSetting.objects.first()
    cache.set("system_settings:first", settings_obj, 60)
    return settings_obj


def header_data(request):
    active_ticket_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
    system_settings = _get_system_settings()

    system_name = system_settings.system_name if system_settings else "Ticket Management System"
    system_logo_url = system_settings.system_logo.url if system_settings and system_settings.system_logo else None
    date_format = system_settings.date_format if system_settings else "Y-m-d"

    if request.user.is_authenticated:
        notifications = (
            Notification.objects.filter(user=request.user)
            .only("id", "content", "is_read", "created_at", "url")
            .order_by("-created_at")[:5]
        )
        unread_notification_count = Notification.objects.filter(user=request.user, is_read=False).count()

        threads = MessageThread.objects.filter(participants=request.user).values_list("id", flat=True)
        unread_messages_qs = (
            Message.objects.filter(thread_id__in=threads, is_read=False)
            .exclude(sender=request.user)
            .select_related("sender")
            .only("id", "content", "created_at", "sender__username", "sender__email")
        )
        unread_message_count = unread_messages_qs.count()
        messages = unread_messages_qs.order_by("-created_at")[:5]

        user_tickets = Ticket.objects.filter(technician=request.user)
        ticket_stats = user_tickets.aggregate(total_tickets=Count("id"))
        total_tickets = ticket_stats["total_tickets"] or 0
        open_tickets = user_tickets.filter(status="pending").count()
        closed_tickets = user_tickets.filter(status="completed").count()
        overdue_tickets = user_tickets.filter(
            deadline__lt=timezone.now(),
            status__in=["pending", "in_progress"],
        ).count()
    else:
        notifications = []
        unread_notification_count = 0
        messages = []
        unread_message_count = 0
        total_tickets = 0
        open_tickets = 0
        closed_tickets = 0
        overdue_tickets = 0

    return {
        "system_name": system_name,
        "system_logo_url": system_logo_url,
        "date_format": date_format,
        "header_notifications": notifications,
        "header_unread_count": unread_notification_count,
        "header_messages": messages,
        "unread_message_count": unread_message_count,
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "my_tickets": total_tickets,
        "closed_tickets": closed_tickets,
        "overdue_tickets": overdue_tickets,
        "active_ticket_profile": active_ticket_profile,
        "system_settings": system_settings,
    }
