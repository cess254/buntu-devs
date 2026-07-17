from __future__ import annotations

from core.models import Notification


class NotificationServiceError(Exception):
    pass


def _assert_user_in_organization(*, organization, user, label: str = "User"):
    if not user or getattr(user, "organization_id", None) != organization.id:
        raise NotificationServiceError(f"{label} does not belong to the active organization.")


def _coerce_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
    raise NotificationServiceError("Boolean value is invalid.")


def serialize_notification(notification):
    return {
        "id": notification.id,
        "content": notification.content,
        "url": notification.url,
        "target_id": notification.target_id,
        "target_type": notification.target_type,
        "is_read": notification.is_read,
        "created_at": notification.created_at.isoformat(),
    }


def serialize_notification_preferences(user):
    return {
        "email_notifications_enabled": user.email_notifications_enabled,
        "email_new_ticket_assigned": user.email_new_ticket_assigned,
        "email_ticket_status_change": user.email_ticket_status_change,
        "email_new_comment": user.email_new_comment,
        "notify_on_assignment": user.notify_on_assignment,
        "notify_on_completion": user.notify_on_completion,
        "notify_on_new_comment": user.notify_on_new_comment,
        "notify_on_sla_breach": user.notify_on_sla_breach,
        "in_app_notifications_enabled": user.in_app_notifications_enabled,
        "desktop_new_ticket_assigned": user.desktop_new_ticket_assigned,
        "desktop_ticket_status_change": user.desktop_ticket_status_change,
        "desktop_new_comment": user.desktop_new_comment,
        "default_comment_visibility": user.default_comment_visibility,
        "notify_on_comment_reply": user.notify_on_comment_reply,
        "notify_on_mention": user.notify_on_mention,
    }


def list_notifications_for_user(*, organization, user, unread_only: bool = False, limit: int = 100):
    _assert_user_in_organization(organization=organization, user=user)
    queryset = Notification.objects.filter(user=user, user__organization=organization).order_by("-created_at")
    if unread_only:
        queryset = queryset.filter(is_read=False)
    return queryset[: max(1, min(limit, 500))]


def count_unread_notifications_for_user(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return Notification.objects.filter(user=user, user__organization=organization, is_read=False).count()


def mark_notification_as_read(*, organization, user, notification_id: int):
    _assert_user_in_organization(organization=organization, user=user)
    notification = Notification.objects.filter(
        id=notification_id,
        user=user,
        user__organization=organization,
    ).first()
    if not notification:
        raise NotificationServiceError("Notification not found in the active organization.")
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=["is_read"])
    return notification


def mark_all_notifications_as_read(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return Notification.objects.filter(user=user, user__organization=organization, is_read=False).update(is_read=True)


def delete_all_notifications_for_user(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    deleted_count, _ = Notification.objects.filter(user=user, user__organization=organization).delete()
    return deleted_count


def delete_notification_for_user(*, organization, user, notification_id: int):
    _assert_user_in_organization(organization=organization, user=user)
    deleted_count, _ = Notification.objects.filter(
        id=notification_id,
        user=user,
        user__organization=organization,
    ).delete()
    if not deleted_count:
        raise NotificationServiceError("Notification not found in the active organization.")
    return deleted_count


def get_notification_preferences(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return user


def update_notification_preferences(*, organization, user, updates: dict):
    _assert_user_in_organization(organization=organization, user=user)

    mutable = {
        "email_notifications_enabled",
        "email_new_ticket_assigned",
        "email_ticket_status_change",
        "email_new_comment",
        "notify_on_assignment",
        "notify_on_completion",
        "notify_on_new_comment",
        "notify_on_sla_breach",
        "in_app_notifications_enabled",
        "desktop_new_ticket_assigned",
        "desktop_ticket_status_change",
        "desktop_new_comment",
        "default_comment_visibility",
        "notify_on_comment_reply",
        "notify_on_mention",
    }
    unknown = set(updates.keys()) - mutable
    if unknown:
        raise NotificationServiceError(f"Unsupported notification fields: {', '.join(sorted(unknown))}.")

    changed_fields = set()
    for field in mutable - {"default_comment_visibility"}:
        if field in updates:
            setattr(user, field, _coerce_bool(updates.get(field)))
            changed_fields.add(field)

    if "default_comment_visibility" in updates:
        visibility = str(updates.get("default_comment_visibility") or "").strip().lower()
        if visibility not in {"public", "private"}:
            raise NotificationServiceError("Field 'default_comment_visibility' is invalid.")
        user.default_comment_visibility = visibility
        changed_fields.add("default_comment_visibility")

    if changed_fields:
        user.save(update_fields=sorted(changed_fields))

    return user
