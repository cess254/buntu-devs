import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.db import IntegrityError
from django.db.models import Avg
from django.db.models import DurationField
from django.db.models import ExpressionWrapper
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.decorators import permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

from helpdesk.apps.automation.services.rule_engine import enqueue_triggered_rules
from helpdesk.apps.automation.services.rule_engine import SUPPORTED_TRIGGERS

from .models import AnalyticsSnapshot
from .models import AuditLog
from .models import AutomationRule
from .models import Client
from .models import SLAPolicy
from .models import Ticket
from .models import User
from .models import WebhookDelivery
from .models import WebhookEndpoint
from .realtime import broadcast_ticket_event
from .services.rbac import get_permission_codes_for_user
from .services.rbac import has_permission
from .services.message_service import MessageServiceError
from .services.message_service import count_unread_messages_for_user
from .services.message_service import delete_all_received_messages
from .services.message_service import delete_message_for_user
from .services.message_service import list_messages_for_user
from .services.message_service import mark_all_messages_as_read
from .services.message_service import send_message
from .services.message_service import serialize_message
from .services.notification_service import NotificationServiceError
from .services.notification_service import count_unread_notifications_for_user
from .services.notification_service import delete_all_notifications_for_user
from .services.notification_service import delete_notification_for_user
from .services.notification_service import get_notification_preferences
from .services.notification_service import list_notifications_for_user
from .services.notification_service import mark_all_notifications_as_read
from .services.notification_service import mark_notification_as_read
from .services.notification_service import serialize_notification
from .services.notification_service import serialize_notification_preferences
from .services.notification_service import update_notification_preferences
from .services.tenant import TenantResolutionError
from .services.tenant import resolve_user_organization
from .services.ticket_domain import TicketDomainError
from .services.ticket_domain import TicketListFilters
from .services.ticket_domain import bulk_update_tickets
from .services.ticket_domain import create_ticket
from .services.ticket_domain import create_ticket_comment
from .services.ticket_domain import list_ticket_comments
from .services.ticket_domain import list_tickets_for_organization
from .services.ticket_domain import transition_ticket
from .services.ticket_domain import update_ticket
from .services.user_service import UserServiceError
from .services.user_service import change_user_password
from .services.user_service import get_user_profile
from .services.user_service import get_user_settings
from .services.user_service import serialize_user_profile
from .services.user_service import serialize_user_settings
from .services.user_service import update_user_profile
from .services.user_service import update_user_settings
from .tasks import deliver_webhook


def _request_id(request):
    return getattr(request, "request_id", "")


def _error(request, code, message, status_code=status.HTTP_400_BAD_REQUEST, details=None):
    payload = {
        "error": {
            "code": code,
            "message": message,
        },
        "request_id": _request_id(request),
    }
    if details is not None:
        payload["error"]["details"] = details
    return Response(payload, status=status_code)


def _ok(request, data=None, status_code=status.HTTP_200_OK):
    payload = {"request_id": _request_id(request), "data": data or {}}
    return Response(payload, status=status_code)


def _service_error(request, exc, *, tenant_code="tenant_violation"):
    message = str(exc)
    lowered = message.lower()
    if "not found" in lowered:
        return _error(request, "not_found", message, status.HTTP_404_NOT_FOUND)
    if "does not belong" in lowered or "active organization" in lowered or "outside the active organization" in lowered:
        return _error(request, tenant_code, message, status.HTTP_403_FORBIDDEN)
    return _error(request, "validation_error", message, status.HTTP_400_BAD_REQUEST)


def _authenticate_request(request, required_permission=None, required_scope=None):
    auth_header = request.headers.get("Authorization", "")
    jwt_auth = JWTAuthentication()

    if not auth_header.lower().startswith("bearer "):
        return None, None, _error(
            request,
            "auth_missing",
            "Bearer access token is required.",
            status.HTTP_401_UNAUTHORIZED,
        )

    token = auth_header.split(" ", 1)[1].strip()
    if not token:
        return None, None, _error(
            request,
            "auth_missing",
            "Bearer access token is required.",
            status.HTTP_401_UNAUTHORIZED,
        )

    try:
        validated = jwt_auth.get_validated_token(token)
        user = jwt_auth.get_user(validated)
    except Exception:
        return None, None, _error(
            request,
            "auth_invalid",
            "Invalid or expired access token.",
            status.HTTP_401_UNAUTHORIZED,
        )

    if not user or not user.is_authenticated:
        return None, None, _error(
            request,
            "auth_invalid",
            "Invalid or expired access token.",
            status.HTTP_401_UNAUTHORIZED,
        )

    requested_org = request.headers.get("X-Organization-ID")
    requested_org_id = None
    if requested_org:
        if not str(requested_org).isdigit():
            return None, None, _error(
                request,
                "tenant_invalid",
                "X-Organization-ID must be numeric.",
                status.HTTP_400_BAD_REQUEST,
            )
        requested_org_id = int(requested_org)

    try:
        organization = resolve_user_organization(user, requested_org_id=requested_org_id)
    except TenantResolutionError as exc:
        return None, None, _error(
            request,
            "tenant_missing",
            str(exc),
            status.HTTP_403_FORBIDDEN,
        )

    token_org_id = validated.get("org_id")
    if token_org_id and int(token_org_id) != int(organization.id):
        return None, None, _error(
            request,
            "tenant_claim_mismatch",
            "Token tenant claim does not match resolved organization.",
            status.HTTP_403_FORBIDDEN,
        )

    if required_permission and not has_permission(user, required_permission, organization=organization):
        return None, None, _error(
            request,
            "permission_denied",
            "You do not have permission for this action.",
            status.HTTP_403_FORBIDDEN,
        )

    return user, organization, None


def _audit(request, organization, actor, action, target_type=None, target_id=None, metadata=None):
    ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR")
    AuditLog.objects.create(
        organization=organization,
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=str(target_id) if target_id is not None else None,
        metadata=metadata or {},
        ip_address=ip,
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
    )


def _set_refresh_cookie(response, refresh_token):
    max_age = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())
    response.set_cookie(
        "refresh_token",
        refresh_token,
        max_age=max_age,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
    )


def _clear_refresh_cookie(response):
    response.delete_cookie("refresh_token")


@api_view(["GET"])
@permission_classes([AllowAny])
def api_health(request):
    return _ok(
        request,
        {
            "status": "ok",
            "service": "ticket-management-api",
            "version": "v1",
            "time": timezone.now().isoformat(),
        },
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def auth_login(request):
    email = (request.data.get("email") or "").strip().lower()
    password = request.data.get("password") or ""

    if not email or not password:
        return _error(request, "validation_error", "Both email and password are required.")

    user = authenticate(request, email=email, password=password)
    if not user:
        return _error(request, "invalid_credentials", "Invalid email or password.", status.HTTP_401_UNAUTHORIZED)

    if getattr(user, "is_locked", None) and user.is_locked():
        return _error(request, "account_locked", "Account is locked. Try again later.", status.HTTP_423_LOCKED)

    if not user.organization:
        return _error(request, "tenant_missing", "User is not assigned to an organization.", status.HTTP_403_FORBIDDEN)

    refresh = RefreshToken.for_user(user)
    refresh["org_id"] = user.organization_id
    refresh["role"] = user.role
    access = refresh.access_token

    _audit(
        request,
        user.organization,
        user,
        "auth.login",
        target_type="user",
        target_id=user.id,
    )

    response = _ok(
        request,
        {
            "access_token": str(access),
            "refresh_token": str(refresh),
            "token_type": "Bearer",
            "expires_in": int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()),
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "organization_id": user.organization_id,
            },
        },
    )
    _set_refresh_cookie(response, str(refresh))
    return response


@api_view(["POST"])
@permission_classes([AllowAny])
def auth_refresh(request):
    presented = request.data.get("refresh") or request.COOKIES.get("refresh_token")
    if not presented:
        return _error(request, "refresh_missing", "Refresh token not provided.", status.HTTP_401_UNAUTHORIZED)

    try:
        refresh = RefreshToken(presented)
        user_id = refresh.get("user_id")
        user = User.objects.filter(id=user_id).select_related("organization").first()
        if not user:
            return _error(request, "user_not_found", "Refresh token user not found.", status.HTTP_401_UNAUTHORIZED)

        jti = refresh.get("jti")
        already_blacklisted = BlacklistedToken.objects.filter(token__jti=jti).exists()
        if already_blacklisted:
            outstanding = OutstandingToken.objects.filter(user=user)
            for token in outstanding:
                BlacklistedToken.objects.get_or_create(token=token)
            if user.organization:
                _audit(
                    request,
                    user.organization,
                    user,
                    "auth.refresh_reuse_detected",
                    target_type="user",
                    target_id=user.id,
                )
            response = _error(request, "refresh_reused", "Refresh token reuse detected. Re-authentication required.", status.HTTP_401_UNAUTHORIZED)
            _clear_refresh_cookie(response)
            return response

        outstanding = OutstandingToken.objects.filter(jti=jti).first()
        if outstanding:
            BlacklistedToken.objects.get_or_create(token=outstanding)

        new_refresh = RefreshToken.for_user(user)
        new_refresh["org_id"] = user.organization_id
        new_refresh["role"] = user.role
        access = new_refresh.access_token

        if user.organization:
            _audit(
                request,
                user.organization,
                user,
                "auth.refresh",
                target_type="user",
                target_id=user.id,
            )

        response = _ok(
            request,
            {
                "access_token": str(access),
                "refresh_token": str(new_refresh),
                "token_type": "Bearer",
                "expires_in": int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds()),
            },
        )
        _set_refresh_cookie(response, str(new_refresh))
        return response
    except Exception:
        response = _error(request, "refresh_invalid", "Invalid or expired refresh token.", status.HTTP_401_UNAUTHORIZED)
        _clear_refresh_cookie(response)
        return response


@api_view(["POST"])
@permission_classes([AllowAny])
def auth_logout(request):
    presented = request.data.get("refresh") or request.COOKIES.get("refresh_token")
    if presented:
        try:
            token = RefreshToken(presented)
            jti = token.get("jti")
            outstanding = OutstandingToken.objects.filter(jti=jti).first()
            if outstanding:
                BlacklistedToken.objects.get_or_create(token=outstanding)
        except Exception:
            pass

    user = request.user if request.user and request.user.is_authenticated else None
    if user and user.organization:
        _audit(request, user.organization, user, "auth.logout", target_type="user", target_id=user.id)

    response = _ok(request, {"logged_out": True})
    _clear_refresh_cookie(response)
    return response


@api_view(["GET"])
@permission_classes([AllowAny])
def api_permissions(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="rbac.read",
        required_scope="rbac.read",
    )
    if error:
        return error

    permissions = sorted(get_permission_codes_for_user(user, organization=organization)) if user else []
    return _ok(
        request,
        {
            "organization_id": organization.id,
            "user_permissions": permissions,
        },
    )


@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def api_users_me(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="user.profile",
        required_scope="user.read",
    )
    if error:
        return error

    if request.method == "GET":
        try:
            current_user = get_user_profile(organization=organization, user=user)
        except UserServiceError as exc:
            return _service_error(request, exc)
        return _ok(request, serialize_user_profile(current_user))

    if not isinstance(request.data, dict) or not request.data:
        return _error(request, "validation_error", "At least one profile field is required.")

    try:
        updated_user = update_user_profile(
            organization=organization,
            user=user,
            updates=request.data,
        )
    except UserServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "user.profile.update",
        target_type="user",
        target_id=user.id,
    )
    return _ok(request, serialize_user_profile(updated_user))


@api_view(["POST"])
@permission_classes([AllowAny])
def api_users_change_password(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="user.password.change",
        required_scope="user.write",
    )
    if error:
        return error

    current_password = request.data.get("current_password") or ""
    new_password = request.data.get("new_password") or ""
    try:
        change_user_password(
            organization=organization,
            user=user,
            current_password=current_password,
            new_password=new_password,
        )
    except UserServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "user.password.change",
        target_type="user",
        target_id=user.id,
    )
    return _ok(request, {"password_changed": True})


@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def api_user_settings(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="user.settings",
        required_scope="user.read",
    )
    if error:
        return error

    if request.method == "GET":
        try:
            current_user = get_user_settings(organization=organization, user=user)
        except UserServiceError as exc:
            return _service_error(request, exc)
        return _ok(request, serialize_user_settings(current_user))

    if not isinstance(request.data, dict) or not request.data:
        return _error(request, "validation_error", "At least one settings field is required.")

    try:
        updated_user = update_user_settings(
            organization=organization,
            user=user,
            updates=request.data,
        )
    except UserServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "user.settings.update",
        target_type="user",
        target_id=user.id,
    )
    return _ok(request, serialize_user_settings(updated_user))


@api_view(["GET"])
@permission_classes([AllowAny])
def api_notifications(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="notification.manage",
        required_scope="notification.read",
    )
    if error:
        return error

    unread_only_raw = str(request.GET.get("unread_only", "false")).strip().lower()
    unread_only = unread_only_raw in {"1", "true", "yes", "on"}
    limit_raw = request.GET.get("limit", 100)
    try:
        limit = int(limit_raw)
    except (TypeError, ValueError):
        return _error(request, "validation_error", "Query parameter 'limit' must be an integer.")

    try:
        notifications = list_notifications_for_user(
            organization=organization,
            user=user,
            unread_only=unread_only,
            limit=limit,
        )
        unread_count = count_unread_notifications_for_user(organization=organization, user=user)
    except NotificationServiceError as exc:
        return _service_error(request, exc)

    return _ok(
        request,
        {
            "results": [serialize_notification(item) for item in notifications],
            "unread_count": unread_count,
        },
    )


@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def api_notification_preferences(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="notification.manage",
        required_scope="notification.write",
    )
    if error:
        return error

    if request.method == "GET":
        try:
            current_user = get_notification_preferences(organization=organization, user=user)
        except NotificationServiceError as exc:
            return _service_error(request, exc)
        return _ok(request, serialize_notification_preferences(current_user))

    if not isinstance(request.data, dict) or not request.data:
        return _error(request, "validation_error", "At least one notification preference field is required.")

    try:
        updated_user = update_notification_preferences(
            organization=organization,
            user=user,
            updates=request.data,
        )
    except NotificationServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "notification.preferences.update",
        target_type="user",
        target_id=user.id,
    )
    return _ok(request, serialize_notification_preferences(updated_user))


@api_view(["POST"])
@permission_classes([AllowAny])
def api_notification_mark_read(request, notification_id):
    user, organization, error = _authenticate_request(
        request,
        required_permission="notification.manage",
        required_scope="notification.write",
    )
    if error:
        return error

    try:
        notification = mark_notification_as_read(
            organization=organization,
            user=user,
            notification_id=notification_id,
        )
    except NotificationServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "notification.read",
        target_type="notification",
        target_id=notification.id,
    )
    return _ok(request, {"id": notification.id, "is_read": notification.is_read})


@api_view(["POST"])
@permission_classes([AllowAny])
def api_notifications_mark_all_read(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="notification.manage",
        required_scope="notification.write",
    )
    if error:
        return error

    try:
        marked_count = mark_all_notifications_as_read(organization=organization, user=user)
    except NotificationServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "notification.read_all",
        target_type="notification",
        metadata={"updated_count": marked_count},
    )
    return _ok(request, {"updated_count": marked_count})


@api_view(["DELETE"])
@permission_classes([AllowAny])
def api_notifications_delete_all(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="notification.manage",
        required_scope="notification.write",
    )
    if error:
        return error

    try:
        deleted_count = delete_all_notifications_for_user(organization=organization, user=user)
    except NotificationServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "notification.delete_all",
        target_type="notification",
        metadata={"deleted_count": deleted_count},
    )
    return _ok(request, {"deleted_count": deleted_count})


@api_view(["DELETE"])
@permission_classes([AllowAny])
def api_notification_delete(request, notification_id):
    user, organization, error = _authenticate_request(
        request,
        required_permission="notification.manage",
        required_scope="notification.write",
    )
    if error:
        return error

    try:
        delete_notification_for_user(
            organization=organization,
            user=user,
            notification_id=notification_id,
        )
    except NotificationServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "notification.delete",
        target_type="notification",
        target_id=notification_id,
    )
    return _ok(request, {"deleted": True})


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def api_messages(request):
    if request.method == "GET":
        user, organization, error = _authenticate_request(
            request,
            required_permission="message.read",
            required_scope="message.read",
        )
        if error:
            return error

        filter_option = request.GET.get("filter", "all")
        thread_id_raw = request.GET.get("thread_id")
        limit_raw = request.GET.get("limit", 100)

        thread_id = None
        if thread_id_raw not in {None, ""}:
            if str(thread_id_raw).isdigit():
                thread_id = int(thread_id_raw)
            else:
                return _error(request, "validation_error", "Query parameter 'thread_id' must be numeric.")

        try:
            limit = int(limit_raw)
        except (TypeError, ValueError):
            return _error(request, "validation_error", "Query parameter 'limit' must be an integer.")

        try:
            messages_list = list_messages_for_user(
                organization=organization,
                user=user,
                filter_option=filter_option,
                thread_id=thread_id,
                limit=limit,
            )
            unread_count = count_unread_messages_for_user(organization=organization, user=user)
        except MessageServiceError as exc:
            return _service_error(request, exc)

        return _ok(
            request,
            {
                "results": [serialize_message(message) for message in messages_list],
                "unread_count": unread_count,
            },
        )

    user, organization, error = _authenticate_request(
        request,
        required_permission="message.send",
        required_scope="message.write",
    )
    if error:
        return error

    recipient_id_raw = request.data.get("recipient_id")
    thread_id_raw = request.data.get("thread_id")
    recipient_id = None
    thread_id = None

    if recipient_id_raw not in {None, ""}:
        if isinstance(recipient_id_raw, int):
            recipient_id = recipient_id_raw
        elif str(recipient_id_raw).isdigit():
            recipient_id = int(str(recipient_id_raw))
        else:
            return _error(request, "validation_error", "Field 'recipient_id' must be numeric.")

    if thread_id_raw not in {None, ""}:
        if isinstance(thread_id_raw, int):
            thread_id = thread_id_raw
        elif str(thread_id_raw).isdigit():
            thread_id = int(str(thread_id_raw))
        else:
            return _error(request, "validation_error", "Field 'thread_id' must be numeric.")

    try:
        message = send_message(
            organization=organization,
            sender=user,
            content=request.data.get("content"),
            recipient_id=recipient_id,
            thread_id=thread_id,
        )
    except MessageServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "message.send",
        target_type="message",
        target_id=message.id,
        metadata={"recipient_id": message.recipient_id, "thread_id": message.thread_id},
    )
    return _ok(request, serialize_message(message), status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
def api_messages_mark_all_read(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="message.read",
        required_scope="message.write",
    )
    if error:
        return error

    try:
        marked_count = mark_all_messages_as_read(organization=organization, user=user)
    except MessageServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "message.read_all",
        target_type="message",
        metadata={"updated_count": marked_count},
    )
    return _ok(request, {"updated_count": marked_count})


@api_view(["DELETE"])
@permission_classes([AllowAny])
def api_messages_delete_all(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="message.read",
        required_scope="message.write",
    )
    if error:
        return error

    try:
        deleted_count = delete_all_received_messages(organization=organization, user=user)
    except MessageServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "message.delete_all",
        target_type="message",
        metadata={"deleted_count": deleted_count},
    )
    return _ok(request, {"deleted_count": deleted_count})


@api_view(["DELETE"])
@permission_classes([AllowAny])
def api_message_delete(request, message_id):
    user, organization, error = _authenticate_request(
        request,
        required_permission="message.read",
        required_scope="message.write",
    )
    if error:
        return error

    try:
        delete_message_for_user(
            organization=organization,
            user=user,
            message_id=message_id,
        )
    except MessageServiceError as exc:
        return _service_error(request, exc)

    _audit(
        request,
        organization,
        user,
        "message.delete",
        target_type="message",
        target_id=message_id,
    )
    return _ok(request, {"deleted": True})


@api_view(["GET", "POST", "PATCH"])
@permission_classes([AllowAny])
def api_tickets(request):
    if request.method == "GET":
        user, organization, error = _authenticate_request(
            request,
            required_permission="ticket.read",
            required_scope="ticket.read",
        )
        if error:
            return error

        status_filter = request.GET.get("status") or None
        priority_filter = request.GET.get("priority") or None
        assignee_id_raw = request.GET.get("assignee_id") or None
        assignee_id = int(assignee_id_raw) if assignee_id_raw and assignee_id_raw.isdigit() else None
        limit = min(int(request.GET.get("limit", 50)), 200)

        tickets = list_tickets_for_organization(
            organization,
            TicketListFilters(
                status=status_filter,
                priority=priority_filter,
                assignee_id=assignee_id,
                limit=limit,
            ),
        )
        return _ok(
            request,
            {
                "results": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "description": t.description,
                        "status": t.status,
                        "priority": t.priority,
                        "client_id": t.client_id,
                        "client_name": t.client.name if t.client else None,
                        "technician_id": t.technician_id,
                        "deadline": t.deadline.isoformat() if t.deadline else None,
                        "created_at": t.created_at.isoformat(),
                        "resolved_at": t.resolved_at.isoformat() if t.resolved_at else None,
                    }
                    for t in tickets
                ]
            },
        )

    if request.method == "PATCH":
        user, organization, error = _authenticate_request(
            request,
            required_permission="ticket.update",
            required_scope="ticket.write",
        )
        if error:
            return error

        ticket_ids = request.data.get("ticket_ids") or []
        updates = request.data.get("updates") or {}
        if not isinstance(ticket_ids, list) or not ticket_ids:
            return _error(request, "validation_error", "Field 'ticket_ids' must be a non-empty array.")
        if not isinstance(updates, dict) or not updates:
            return _error(request, "validation_error", "Field 'updates' must be a non-empty object.")

        status_value = updates.get("status")
        priority_value = updates.get("priority")
        technician_id = updates.get("technician_id") if "technician_id" in updates else None

        if status_value and status_value not in {"pending", "pending_approval", "completed", "rejected"}:
            return _error(request, "validation_error", "Invalid status value.")
        if status_value and not has_permission(user, "ticket.transition", organization=organization):
            return _error(
                request,
                "permission_denied",
                "You do not have permission for this action.",
                status.HTTP_403_FORBIDDEN,
            )
        if priority_value and priority_value not in {"low", "medium", "high"}:
            return _error(request, "validation_error", "Invalid priority value.")

        technician = None
        if "technician_id" in updates and technician_id:
            technician = User.objects.filter(id=technician_id, organization=organization).first()
            if not technician:
                return _error(request, "not_found", "Technician not found in tenant.", status.HTTP_404_NOT_FOUND)

        try:
            tickets = bulk_update_tickets(
                organization=organization,
                actor=user,
                ticket_ids=ticket_ids,
                updates=updates,
                technician=technician,
            )
        except TicketDomainError as exc:
            return _error(request, "tenant_violation", str(exc), status.HTTP_403_FORBIDDEN)
        if not tickets:
            return _error(request, "not_found", "No tenant tickets found for provided IDs.", status.HTTP_404_NOT_FOUND)

        updated_ids = [ticket.id for ticket in tickets]
        for ticket in tickets:
            broadcast_ticket_event(
                organization.id,
                ticket.id,
                "ticket.bulk_updated",
                {"status": ticket.status, "priority": ticket.priority},
            )
            enqueue_triggered_rules(
                organization=organization,
                trigger="ticket.updated",
                ticket=ticket,
                payload={"source": "bulk_patch", "updates": updates},
            )

        _audit(
            request,
            organization,
            user,
            "ticket.bulk_update",
            target_type="ticket",
            metadata={"ticket_ids": updated_ids, "updates": updates},
        )
        return _ok(request, {"updated_count": len(updated_ids), "ticket_ids": updated_ids})

    user, organization, error = _authenticate_request(
        request,
        required_permission="ticket.create",
        required_scope="ticket.write",
    )
    if error:
        return error

    title = (request.data.get("title") or "").strip()
    description = (request.data.get("description") or "").strip()
    priority = (request.data.get("priority") or "medium").lower()
    client_id = request.data.get("client_id")
    technician_id = request.data.get("technician_id")
    deadline_raw = request.data.get("deadline")

    if not title:
        return _error(request, "validation_error", "Field 'title' is required.")
    if priority not in {"low", "medium", "high"}:
        return _error(request, "validation_error", "Priority must be one of: low, medium, high.")

    client = None
    if client_id:
        client = Client.objects.filter(id=client_id, organization=organization).first()
        if not client:
            return _error(request, "not_found", "Client not found in tenant.", status.HTTP_404_NOT_FOUND)
    else:
        client = Client.objects.filter(organization=organization).first()
        if not client:
            return _error(request, "validation_error", "No default tenant client exists. Provide client_id.")

    technician = None
    if technician_id:
        technician = User.objects.filter(id=technician_id, organization=organization).first()
        if not technician:
            return _error(request, "not_found", "Technician not found in tenant.", status.HTTP_404_NOT_FOUND)

    creator = user or User.objects.filter(organization=organization, role="admin").first()
    if not creator:
        return _error(request, "validation_error", "No creator user available in organization.")

    deadline = parse_datetime(deadline_raw) if deadline_raw else None
    try:
        ticket = create_ticket(
            organization=organization,
            creator=creator,
            team=creator.team,
            title=title,
            description=description,
            priority=priority,
            client=client,
            technician=technician,
            deadline=deadline,
        )
    except TicketDomainError as exc:
        return _error(request, "tenant_violation", str(exc), status.HTTP_403_FORBIDDEN)

    _audit(
        request,
        organization,
        user,
        "ticket.create",
        target_type="ticket",
        target_id=ticket.id,
        metadata={"priority": priority},
    )
    broadcast_ticket_event(
        organization.id,
        ticket.id,
        "ticket.created",
        {"status": ticket.status, "priority": ticket.priority},
    )
    enqueue_triggered_rules(
        organization=organization,
        trigger="ticket.created",
        ticket=ticket,
        payload={"status": ticket.status, "priority": ticket.priority},
    )
    return _ok(request, {"id": ticket.id, "title": ticket.title, "status": ticket.status}, status.HTTP_201_CREATED)


@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def api_ticket_update(request, ticket_id):
    if request.method == "GET":
        user, organization, error = _authenticate_request(
            request,
            required_permission="ticket.read",
            required_scope="ticket.read",
        )
        if error:
            return error

        ticket = get_object_or_404(
            Ticket.objects.select_related("client", "technician", "creator"),
            id=ticket_id,
            organization=organization,
        )
        return _ok(
            request,
            {
                "id": ticket.id,
                "title": ticket.title,
                "description": ticket.description,
                "status": ticket.status,
                "priority": ticket.priority,
                "client_id": ticket.client_id,
                "client_name": ticket.client.name if ticket.client else None,
                "technician_id": ticket.technician_id,
                "technician_email": ticket.technician.email if ticket.technician else None,
                "creator_id": ticket.creator_id,
                "deadline": ticket.deadline.isoformat() if ticket.deadline else None,
                "created_at": ticket.created_at.isoformat(),
                "resolved_at": ticket.resolved_at.isoformat() if ticket.resolved_at else None,
            },
        )

    user, organization, error = _authenticate_request(
        request,
        required_permission="ticket.update",
        required_scope="ticket.write",
    )
    if error:
        return error

    ticket = get_object_or_404(Ticket, id=ticket_id, organization=organization)
    old_status = ticket.status
    updates = {}

    if "title" in request.data:
        updates["title"] = str(request.data.get("title") or "").strip()
    if "description" in request.data:
        updates["description"] = str(request.data.get("description") or "").strip()
    if "priority" in request.data:
        priority = str(request.data.get("priority")).lower()
        if priority not in {"low", "medium", "high"}:
            return _error(request, "validation_error", "Priority must be one of: low, medium, high.")
        updates["priority"] = priority
    if "deadline" in request.data:
        deadline_raw = request.data.get("deadline")
        updates["deadline"] = parse_datetime(deadline_raw) if deadline_raw else None

    technician = None
    if "technician_id" in request.data and request.data.get("technician_id"):
        technician = get_object_or_404(User, id=request.data.get("technician_id"), organization=organization)
    if "technician_id" in request.data:
        updates["technician_id"] = request.data.get("technician_id")

    if "status" in request.data:
        updates["status"] = str(request.data.get("status"))
        if not has_permission(user, "ticket.transition", organization=organization):
            return _error(
                request,
                "permission_denied",
                "You do not have permission for this action.",
                status.HTTP_403_FORBIDDEN,
            )

    try:
        ticket = update_ticket(
            organization=organization,
            actor=user,
            ticket=ticket,
            updates=updates,
            technician=technician,
        )
    except TicketDomainError as exc:
        return _error(request, "tenant_violation", str(exc), status.HTTP_403_FORBIDDEN)

    _audit(
        request,
        organization,
        user,
        "ticket.update",
        target_type="ticket",
        target_id=ticket.id,
        metadata={"old_status": old_status, "new_status": ticket.status},
    )
    broadcast_ticket_event(
        organization.id,
        ticket.id,
        "ticket.updated",
        {"status": ticket.status, "priority": ticket.priority},
    )
    enqueue_triggered_rules(
        organization=organization,
        trigger="ticket.updated",
        ticket=ticket,
        payload={"status": ticket.status, "priority": ticket.priority},
    )
    return _ok(request, {"id": ticket.id, "status": ticket.status, "priority": ticket.priority})


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def api_ticket_comment(request, ticket_id):
    if request.method == "GET":
        user, organization, error = _authenticate_request(
            request,
            required_permission="ticket.read",
            required_scope="ticket.read",
        )
        if error:
            return error

        ticket = get_object_or_404(Ticket, id=ticket_id, organization=organization)
        try:
            comments = list_ticket_comments(ticket, organization=organization, limit=500)
        except TicketDomainError as exc:
            return _error(request, "tenant_violation", str(exc), status.HTTP_403_FORBIDDEN)
        return _ok(
            request,
            {
                "results": [
                    {
                        "id": comment.id,
                        "content": comment.content,
                        "is_public": comment.is_public,
                        "created_at": comment.created_at.isoformat(),
                        "user_id": comment.user_id,
                        "user_email": comment.user.email if comment.user else None,
                        "client_id": comment.client_id,
                        "client_name": comment.client.name if comment.client else None,
                    }
                    for comment in comments
                ]
            },
        )

    user, organization, error = _authenticate_request(
        request,
        required_permission="ticket.comment",
        required_scope="ticket.write",
    )
    if error:
        return error

    ticket = get_object_or_404(Ticket, id=ticket_id, organization=organization)
    content = (request.data.get("content") or "").strip()
    visibility = (request.data.get("visibility") or "public").lower()

    if not content:
        return _error(request, "validation_error", "Field 'content' is required.")
    if visibility not in {"public", "internal"}:
        return _error(request, "validation_error", "Visibility must be public or internal.")
    if visibility == "internal" and not has_permission(user, "ticket.comment_private", organization=organization):
        return _error(request, "permission_denied", "Missing permission ticket.comment_private.", status.HTTP_403_FORBIDDEN)

    try:
        comment = create_ticket_comment(
            organization=organization,
            ticket=ticket,
            user=user,
            content=content,
            visibility=visibility,
        )
    except TicketDomainError as exc:
        return _error(request, "tenant_violation", str(exc), status.HTTP_403_FORBIDDEN)

    _audit(
        request,
        organization,
        user,
        "ticket.comment.create",
        target_type="comment",
        target_id=comment.id,
        metadata={"ticket_id": ticket.id, "visibility": visibility},
    )
    broadcast_ticket_event(
        organization.id,
        ticket.id,
        "ticket.comment.created",
        {"comment_id": comment.id, "visibility": visibility},
    )
    enqueue_triggered_rules(
        organization=organization,
        trigger="ticket.comment_added",
        ticket=ticket,
        payload={"comment_id": comment.id, "visibility": visibility},
    )
    return _ok(request, {"id": comment.id, "ticket_id": ticket.id}, status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
def api_ticket_transition(request, ticket_id):
    user, organization, error = _authenticate_request(
        request,
        required_permission="ticket.transition",
        required_scope="ticket.write",
    )
    if error:
        return error

    ticket = get_object_or_404(Ticket, id=ticket_id, organization=organization)
    to_status = str(request.data.get("to_status") or "").strip()
    reason = str(request.data.get("reason") or "").strip()

    if not to_status:
        return _error(request, "validation_error", "Field 'to_status' is required.")
    try:
        ticket, transition, old_status = transition_ticket(
            organization=organization,
            actor=user,
            ticket=ticket,
            to_status=to_status,
            reason=reason,
        )
    except TicketDomainError as exc:
        return _error(request, "invalid_transition", str(exc), status.HTTP_403_FORBIDDEN)

    _audit(
        request,
        organization,
        user,
        "ticket.transition",
        target_type="ticket",
        target_id=ticket.id,
        metadata={
            "from_status": old_status,
            "to_status": to_status,
            "transition_id": transition.id if transition else None,
        },
    )
    broadcast_ticket_event(
        organization.id,
        ticket.id,
        "ticket.transitioned",
        {"from_status": old_status, "to_status": to_status},
    )
    enqueue_triggered_rules(
        organization=organization,
        trigger="ticket.transitioned",
        ticket=ticket,
        payload={"from_status": old_status, "to_status": to_status},
    )
    return _ok(request, {"ticket_id": ticket.id, "from_status": old_status, "to_status": to_status})


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def api_automations(request):
    if request.method == "GET":
        user, organization, error = _authenticate_request(
            request,
            required_permission="automation.manage",
            required_scope="automation.read",
        )
        if error:
            return error

        rules = AutomationRule.objects.filter(organization=organization).order_by("-updated_at")[:200]
        return _ok(
            request,
            {
                "results": [
                    {
                        "id": rule.id,
                        "name": rule.name,
                        "version": rule.version,
                        "trigger": rule.trigger,
                        "conditions": rule.conditions,
                        "actions": rule.actions,
                        "is_active": rule.is_active,
                    }
                    for rule in rules
                ]
            },
        )

    user, organization, error = _authenticate_request(
        request,
        required_permission="automation.manage",
        required_scope="automation.write",
    )
    if error:
        return error

    name = (request.data.get("name") or "").strip()
    trigger = (request.data.get("trigger") or "").strip()
    conditions = request.data.get("conditions") or {}
    actions = request.data.get("actions") or {}

    if not name or not trigger:
        return _error(request, "validation_error", "Fields 'name' and 'trigger' are required.")
    if trigger not in SUPPORTED_TRIGGERS:
        return _error(
            request,
            "validation_error",
            f"Trigger must be one of: {', '.join(sorted(SUPPORTED_TRIGGERS))}.",
        )
    if not isinstance(conditions, dict) or not isinstance(actions, dict):
        return _error(request, "validation_error", "Conditions and actions must be JSON objects.")

    try:
        rule = AutomationRule.objects.create(
            organization=organization,
            name=name,
            version=int(request.data.get("version", 1) or 1),
            trigger=trigger,
            conditions=conditions,
            actions=actions,
            created_by=user,
            is_active=bool(request.data.get("is_active", True)),
        )
    except IntegrityError:
        return _error(
            request,
            "duplicate_rule",
            "Automation rule name already exists for this organization.",
            status.HTTP_409_CONFLICT,
        )

    _audit(
        request,
        organization,
        user,
        "automation.create",
        target_type="automation_rule",
        target_id=rule.id,
    )
    return _ok(
        request,
        {"id": rule.id, "name": rule.name, "version": rule.version, "trigger": rule.trigger},
        status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def api_sla_policies(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="ticket.analytics",
        required_scope="analytics.read",
    )
    if error:
        return error

    policies = SLAPolicy.objects.filter(organization=organization, is_active=True).order_by("-is_default", "name")
    return _ok(
        request,
        {
            "results": [
                {
                    "id": p.id,
                    "name": p.name,
                    "first_response_target_minutes": p.first_response_target_minutes,
                    "resolution_target_minutes": p.resolution_target_minutes,
                    "is_default": p.is_default,
                }
                for p in policies
            ]
        },
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def api_analytics_sla(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="ticket.analytics",
        required_scope="analytics.read",
    )
    if error:
        return error

    org_tickets = Ticket.objects.filter(organization=organization)
    total_tickets = org_tickets.count()
    open_tickets = org_tickets.exclude(status="completed").count()
    overdue_open = org_tickets.filter(deadline__lt=timezone.now()).exclude(status="completed").count()
    resolved_queryset = org_tickets.filter(resolved_at__isnull=False).annotate(
        resolution_time=ExpressionWrapper(F("resolved_at") - F("created_at"), output_field=DurationField())
    )
    avg_resolution = resolved_queryset.aggregate(avg=Avg("resolution_time")).get("avg")
    avg_resolution_hours = round(avg_resolution.total_seconds() / 3600, 2) if avg_resolution else None
    breach_rate = round((overdue_open / open_tickets) * 100, 2) if open_tickets else 0.0

    payload = {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "overdue_open_tickets": overdue_open,
        "sla_breach_rate_percent": breach_rate,
        "avg_resolution_hours": avg_resolution_hours,
    }

    AnalyticsSnapshot.objects.update_or_create(
        organization=organization,
        metric_key="sla_overview",
        period_start=timezone.now().date() - timedelta(days=30),
        period_end=timezone.now().date(),
        defaults={"payload": payload},
    )

    return _ok(request, payload)


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def api_webhooks(request):
    if request.method == "GET":
        user, organization, error = _authenticate_request(
            request,
            required_permission="webhook.manage",
            required_scope="automation.read",
        )
        if error:
            return error

        webhooks = WebhookEndpoint.objects.filter(organization=organization).order_by("name")[:200]
        return _ok(
            request,
            {
                "results": [
                    {
                        "id": webhook.id,
                        "name": webhook.name,
                        "target_url": webhook.target_url,
                        "events": webhook.subscribed_events,
                        "is_active": webhook.is_active,
                        "created_at": webhook.created_at.isoformat(),
                    }
                    for webhook in webhooks
                ]
            },
        )

    user, organization, error = _authenticate_request(
        request,
        required_permission="webhook.manage",
        required_scope="automation.write",
    )
    if error:
        return error

    name = (request.data.get("name") or "").strip()
    target_url = (request.data.get("target_url") or "").strip()
    subscribed_events = request.data.get("events") or []

    if not name or not target_url:
        return _error(request, "validation_error", "Fields 'name' and 'target_url' are required.")
    if not isinstance(subscribed_events, list):
        return _error(request, "validation_error", "Field 'events' must be an array.")

    signing_secret = secrets.token_hex(24)
    webhook = WebhookEndpoint.objects.create(
        organization=organization,
        name=name,
        target_url=target_url,
        subscribed_events=subscribed_events,
        signing_secret=signing_secret,
        created_by=user,
    )

    _audit(
        request,
        organization,
        user,
        "webhook.create",
        target_type="webhook",
        target_id=webhook.id,
    )
    return _ok(
        request,
        {
            "id": webhook.id,
            "name": webhook.name,
            "target_url": webhook.target_url,
            "events": webhook.subscribed_events,
            "signing_secret": signing_secret,
        },
        status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def api_webhook_deliveries(request):
    user, organization, error = _authenticate_request(
        request,
        required_permission="webhook.manage",
        required_scope="automation.read",
    )
    if error:
        return error

    queryset = WebhookDelivery.objects.filter(organization=organization).select_related("webhook")
    webhook_id = request.GET.get("webhook_id")
    status_filter = request.GET.get("status")
    limit = min(int(request.GET.get("limit", 100)), 500)
    if webhook_id:
        queryset = queryset.filter(webhook_id=webhook_id)
    if status_filter:
        queryset = queryset.filter(status=status_filter)

    deliveries = queryset.order_by("-created_at")[:limit]
    return _ok(
        request,
        {
            "results": [
                {
                    "id": d.id,
                    "webhook_id": d.webhook_id,
                    "webhook_name": d.webhook.name,
                    "event_type": d.event_type,
                    "status": d.status,
                    "http_status": d.http_status,
                    "attempt": d.attempt,
                    "next_retry_at": d.next_retry_at.isoformat() if d.next_retry_at else None,
                    "created_at": d.created_at.isoformat(),
                }
                for d in deliveries
            ]
        },
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def api_webhook_dispatch_test(request, webhook_id):
    user, organization, error = _authenticate_request(
        request,
        required_permission="webhook.manage",
        required_scope="automation.write",
    )
    if error:
        return error

    webhook = get_object_or_404(WebhookEndpoint, id=webhook_id, organization=organization)
    payload = request.data.get("payload") or {"ping": True, "at": timezone.now().isoformat()}
    delivery = WebhookDelivery.objects.create(
        organization=organization,
        webhook=webhook,
        event_type=str(request.data.get("event_type") or "webhook.test"),
        payload=payload,
        status="pending",
    )
    deliver_webhook.delay(delivery.id)
    _audit(
        request,
        organization,
        user,
        "webhook.dispatch_test",
        target_type="webhook_delivery",
        target_id=delivery.id,
    )
    return _ok(request, {"delivery_id": delivery.id, "status": delivery.status}, status.HTTP_202_ACCEPTED)
