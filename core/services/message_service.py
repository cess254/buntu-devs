from __future__ import annotations

from django.db import transaction
from django.db.models import Count
from django.db.models import Q

from core.models import Message
from core.models import MessageThread
from core.models import User


ROLE_RECIPIENT_ALLOWLIST = {
    "admin": {"admin", "manager", "employee", "client", "observer"},
    "manager": {"admin", "manager", "employee", "client", "observer"},
    "employee": {"admin", "manager"},
    "client": {"admin", "manager"},
    "observer": {"admin", "manager"},
}


class MessageServiceError(Exception):
    pass


def _assert_user_in_organization(*, organization, user, label: str = "User"):
    if not user or getattr(user, "organization_id", None) != organization.id:
        raise MessageServiceError(f"{label} does not belong to the active organization.")


def _resolve_recipient_for_sender(*, organization, sender, recipient_id):
    recipient = User.objects.filter(id=recipient_id, organization=organization, is_active=True).first()
    if not recipient:
        raise MessageServiceError("Recipient was not found in the active organization.")
    if recipient.id == sender.id:
        raise MessageServiceError("Sender cannot message themselves.")
    allowed_roles = ROLE_RECIPIENT_ALLOWLIST.get(sender.role, set())
    if recipient.role not in allowed_roles:
        raise MessageServiceError("Recipient role is not allowed for the sender.")
    return recipient


def _find_or_create_direct_thread(*, sender, recipient):
    thread = (
        MessageThread.objects.filter(participants=sender)
        .filter(participants=recipient)
        .annotate(participant_count=Count("participants"))
        .filter(participant_count=2)
        .order_by("-created_at")
        .first()
    )
    if thread:
        return thread

    with transaction.atomic():
        thread = MessageThread.objects.create()
        thread.participants.add(sender, recipient)
    return thread


def serialize_message(message):
    return {
        "id": message.id,
        "thread_id": message.thread_id,
        "sender_id": message.sender_id,
        "sender_email": message.sender.email if message.sender else None,
        "recipient_id": message.recipient_id,
        "recipient_email": message.recipient.email if message.recipient else None,
        "content": message.content,
        "is_read": message.is_read,
        "created_at": message.created_at.isoformat(),
    }


def list_messages_for_user(*, organization, user, filter_option: str = "all", thread_id=None, limit: int = 100):
    _assert_user_in_organization(organization=organization, user=user)

    sent_q = Q(sender=user)
    received_q = Q(recipient=user) | (Q(thread__participants=user) & ~Q(sender=user))

    queryset = (
        Message.objects.select_related("sender", "recipient", "thread")
        .filter(sender__organization=organization)
        .filter(Q(recipient__isnull=True) | Q(recipient__organization=organization))
    )

    if thread_id is not None:
        thread = (
            MessageThread.objects.filter(id=thread_id, participants=user)
            .filter(participants__organization=organization)
            .distinct()
            .first()
        )
        if not thread:
            raise MessageServiceError("Message thread not found in the active organization.")
        if thread.participants.exclude(organization=organization).exists():
            raise MessageServiceError("Message thread is outside the active organization.")
        queryset = queryset.filter(thread=thread)
    else:
        queryset = queryset.filter(sent_q | received_q)

    option = (filter_option or "all").strip().lower()
    if option == "sent":
        queryset = queryset.filter(sent_q)
    elif option == "unread":
        queryset = queryset.filter(received_q, is_read=False)
    elif option in {"received", "inbox"}:
        queryset = queryset.filter(received_q)
    elif option != "all":
        raise MessageServiceError("Field 'filter' is invalid.")

    return queryset.distinct().order_by("-created_at")[: max(1, min(limit, 500))]


def count_unread_messages_for_user(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return (
        Message.objects.filter(sender__organization=organization)
        .filter(Q(recipient=user) | (Q(thread__participants=user) & ~Q(sender=user)))
        .filter(is_read=False)
        .distinct()
        .count()
    )


def send_message(*, organization, sender, content: str, recipient_id=None, thread_id=None):
    _assert_user_in_organization(organization=organization, user=sender, label="Sender")

    normalized_content = str(content or "").strip()
    if not normalized_content:
        raise MessageServiceError("Field 'content' is required.")

    recipient = None
    thread = None
    if thread_id is not None:
        thread = MessageThread.objects.filter(id=thread_id, participants=sender).distinct().first()
        if not thread:
            raise MessageServiceError("Message thread not found in the active organization.")
        participants = list(thread.participants.filter(organization=organization))
        if len(participants) != thread.participants.count():
            raise MessageServiceError("Message thread is outside the active organization.")
        if recipient_id is not None:
            recipient = next((p for p in participants if p.id == int(recipient_id)), None)
            if not recipient:
                raise MessageServiceError("Recipient is not in the selected thread.")
        else:
            recipient = next((p for p in participants if p.id != sender.id), None)
        if recipient and recipient.id == sender.id:
            recipient = None
    elif recipient_id is not None:
        recipient = _resolve_recipient_for_sender(organization=organization, sender=sender, recipient_id=recipient_id)
        thread = _find_or_create_direct_thread(sender=sender, recipient=recipient)
    else:
        raise MessageServiceError("Either 'recipient_id' or 'thread_id' is required.")

    return Message.objects.create(
        thread=thread,
        sender=sender,
        recipient=recipient,
        content=normalized_content,
    )


def mark_all_messages_as_read(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return (
        Message.objects.filter(sender__organization=organization)
        .filter(Q(recipient=user) | (Q(thread__participants=user) & ~Q(sender=user)))
        .filter(is_read=False)
        .distinct()
        .update(is_read=True)
    )


def delete_all_received_messages(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    deleted_count, _ = Message.objects.filter(
        sender__organization=organization,
        recipient=user,
    ).delete()
    return deleted_count


def delete_message_for_user(*, organization, user, message_id: int):
    _assert_user_in_organization(organization=organization, user=user)
    message = (
        Message.objects.filter(id=message_id, sender__organization=organization)
        .filter(Q(sender=user) | Q(recipient=user) | Q(thread__participants=user))
        .distinct()
        .first()
    )
    if not message:
        raise MessageServiceError("Message not found in the active organization.")
    message.delete()
    return True
