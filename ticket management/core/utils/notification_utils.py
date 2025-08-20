from core.models import SystemSetting, Notification, Message, MessageThread, User
from core.utils.email_utils import send_notification_email
from django.db.models import Q

def send_global_notification(recipient_users, subject, content, url=None, ticket=None, target_id=None, target_type=None):
    """
    Sends notifications based on the global_notification_method setting.

    :param recipient_users: A list or queryset of User objects to notify.
    :param subject: The subject of the notification (for emails/messages).
    :param content: The main content of the notification.
    :param url: Optional URL for in-app notifications.
    :param ticket: Optional Ticket object, useful for linking messages to tickets.
    """
    system_settings = SystemSetting.objects.first()
    if not system_settings:
        print("Error: System settings not found. Cannot send global notification.")
        return

    notification_method = system_settings.global_notification_method

    for user in recipient_users:
        if notification_method == 'email' or notification_method == 'email_and_messages' or notification_method == 'email_and_notifications':
            # Send email
            if user.email:
                send_notification_email(subject, content, [user.email])
            else:
                print(f"Warning: User {user.username} has no email address, skipping email notification.")

        if notification_method == 'in_app' or notification_method == 'email_and_notifications':
            # Create in-app notification
            Notification.objects.create(
                user=user,
                content=content,
                url=url if url else "",
                target_id=target_id,
                target_type=target_type
            )

        if notification_method == 'messages' or notification_method == 'email_and_messages':
            # Create internal message
            # Find or create a message thread between the sender (e.g., system/admin) and the recipient
            # For simplicity, let's assume a system user or the first admin sends the message
            # You might need to adjust this logic based on who is "sending" the notification message
            system_sender = User.objects.filter(role='admin').first() # Or a dedicated system user

            if system_sender:
                # Try to find an existing thread between system_sender and user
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
                print("Warning: No system sender (admin) found for sending internal messages.")
