from core.models import SystemSetting, Notification, Message, MessageThread, User
from core.utils.email_utils import send_notification_email
from django.db.models import Q
import logging


logger = logging.getLogger(__name__)

def send_global_notification(recipient_users, subject, content, url=None, ticket=None, target_id=None, target_type=None, notification_type=None):
    """
    Sends notifications based on the global_notification_method setting and user's granular preferences.

    :param recipient_users: A list or queryset of User objects to notify.
    :param subject: The subject of the notification (for emails/messages).
    :param content: The main content of the notification.
    :param url: Optional URL for in-app notifications.
    :param ticket: Optional Ticket object, useful for linking messages to tickets.
    :param notification_type: A string indicating the type of notification (e.g., 'new_ticket_assigned', 'ticket_status_change', 'new_comment').
    """
    system_settings = SystemSetting.objects.first()
    if not system_settings:
        logger.debug("System settings not found; skipping global notification dispatch.")
        return

    global_notification_method = system_settings.global_notification_method

    for user in recipient_users:
        # Determine if email should be sent based on global settings and user's granular preferences
        send_email_flag = False
        if global_notification_method in ['email', 'email_and_messages', 'email_and_notifications']:
            if user.email_notifications_enabled: # Check overall email toggle
                if user.role == 'employee' and notification_type:
                    # Apply granular control for employees
                    if notification_type == 'new_ticket_assigned' and user.email_new_ticket_assigned:
                        send_email_flag = True
                    elif notification_type == 'ticket_status_change' and user.email_ticket_status_change:
                        send_email_flag = True
                    elif notification_type == 'new_comment' and user.email_new_comment:
                        send_email_flag = True
                    # Add other granular email types here as needed
                elif user.role == 'admin':
                    # Admins receive all emails if email_notifications_enabled is true,
                    # unless specific granular controls are added for admins later.
                    send_email_flag = True
                elif user.role == 'client':
                    # Clients receive all emails if email_notifications_enabled is true,
                    # unless specific granular controls are added for clients later.
                    send_email_flag = True
            
        if send_email_flag and user.email:
            send_notification_email(subject, content, [user.email])
        elif send_email_flag and not user.email:
            logger.warning("User %s has no email address; skipping email notification.", user.username)

        # In-app notifications (no granular control specified for these yet)
        if global_notification_method in ['in_app', 'email_and_notifications']:
            Notification.objects.create(
                user=user,
                content=content,
                url=url if url else "",
                target_id=target_id,
                target_type=target_type
            )

        # Desktop Push Notifications (granular control already exists on User model)
        if notification_type: # Only check granular desktop settings if a notification_type is provided
            if notification_type == 'new_ticket_assigned' and user.desktop_new_ticket_assigned:
                # Logic to trigger desktop push notification (e.g., via WebSocket or a dedicated service)
                logger.debug("Desktop push notification for %s: new_ticket_assigned", user.username)
            elif notification_type == 'ticket_status_change' and user.desktop_ticket_status_change:
                logger.debug("Desktop push notification for %s: ticket_status_change", user.username)
            elif notification_type == 'new_comment' and user.desktop_new_comment:
                logger.debug("Desktop push notification for %s: new_comment", user.username)
            # Add other granular desktop types here as needed

        # Internal messages (no granular control specified for these yet)
        if global_notification_method in ['messages', 'email_and_messages']:
            system_sender = User.objects.filter(role='admin').first() # Or a dedicated system user

            if system_sender:
                thread = MessageThread.objects.filter(
                    Q(participants=system_sender) & Q(participants=user)
                ).first()

                if not thread:
                    thread = MessageThread.objects.create()
                    thread.participants.add(system_sender, user)

                Message.objects.create(
                    thread=thread,
                    sender=system_sender,
                    recipient=user,
                    content=content
                )
            else:
                logger.warning("No system sender (admin) found for sending internal messages.")
