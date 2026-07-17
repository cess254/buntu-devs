from __future__ import annotations

import re

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError

from core.models import User


HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


class UserServiceError(Exception):
    pass


def _assert_user_in_organization(*, organization, user, label: str = "User"):
    if not user or getattr(user, "organization_id", None) != organization.id:
        raise UserServiceError(f"{label} does not belong to the active organization.")


def _coerce_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
    raise UserServiceError("Boolean value is invalid.")


def _coerce_int(value, *, field_name: str, minimum: int | None = None, maximum: int | None = None):
    try:
        coerced = int(value)
    except (TypeError, ValueError):
        raise UserServiceError(f"Field '{field_name}' must be an integer.")

    if minimum is not None and coerced < minimum:
        raise UserServiceError(f"Field '{field_name}' must be >= {minimum}.")
    if maximum is not None and coerced > maximum:
        raise UserServiceError(f"Field '{field_name}' must be <= {maximum}.")
    return coerced


def serialize_user_profile(user):
    return {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "full_name": user.get_full_name().strip(),
        "role": user.role,
        "organization_id": user.organization_id,
        "team_id": user.team_id,
        "phone_number": user.phone_number,
        "specialization": user.specialization,
        "two_factor_enabled": user.two_factor_enabled,
        "profile_picture_url": user.profile_picture.url if user.profile_picture else None,
        "status": user.status,
        "is_active": user.is_active,
        "date_joined": user.date_joined.isoformat() if user.date_joined else None,
        "last_login": user.last_login.isoformat() if user.last_login else None,
    }


def serialize_user_settings(user):
    return {
        "default_ticket_view": user.default_ticket_view,
        "default_ticket_sorting": user.default_ticket_sorting,
        "default_ticket_priority": user.default_ticket_priority,
        "default_ticket_admin_id": user.default_ticket_admin_id,
        "sla_reminder_threshold": user.sla_reminder_threshold,
        "theme_preference": user.theme_preference,
        "accent_color": user.accent_color,
        "language_preference": user.language_preference,
        "timezone_preference": user.timezone_preference,
        "date_format_preference": user.date_format_preference,
    }


def get_user_profile(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return user


def update_user_profile(*, organization, user, updates: dict):
    _assert_user_in_organization(organization=organization, user=user)

    mutable = {
        "first_name",
        "last_name",
        "full_name",
        "email",
        "phone_number",
        "specialization",
        "two_factor_enabled",
        "profile_picture",
        "clear_profile_picture",
    }
    unknown = set(updates.keys()) - mutable
    if unknown:
        raise UserServiceError(f"Unsupported profile fields: {', '.join(sorted(unknown))}.")

    changed_fields = set()
    if "full_name" in updates and "first_name" not in updates and "last_name" not in updates:
        full_name = str(updates.get("full_name") or "").strip()
        name_parts = full_name.split(" ", 1) if full_name else ["", ""]
        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ""
        changed_fields.update({"first_name", "last_name"})

    if "first_name" in updates:
        user.first_name = str(updates.get("first_name") or "").strip()
        changed_fields.add("first_name")

    if "last_name" in updates:
        user.last_name = str(updates.get("last_name") or "").strip()
        changed_fields.add("last_name")

    if "email" in updates:
        email = str(updates.get("email") or "").strip().lower()
        if not email:
            raise UserServiceError("Field 'email' cannot be empty.")
        exists = User.objects.filter(email=email).exclude(id=user.id).exists()
        if exists:
            raise UserServiceError("Email is already in use.")
        user.email = email
        changed_fields.add("email")

    if "phone_number" in updates:
        user.phone_number = str(updates.get("phone_number") or "").strip()
        changed_fields.add("phone_number")

    if "specialization" in updates:
        user.specialization = str(updates.get("specialization") or "").strip()
        changed_fields.add("specialization")

    if "two_factor_enabled" in updates:
        user.two_factor_enabled = _coerce_bool(updates.get("two_factor_enabled"))
        changed_fields.add("two_factor_enabled")

    if "clear_profile_picture" in updates and _coerce_bool(updates.get("clear_profile_picture")):
        if user.profile_picture:
            user.profile_picture.delete(save=False)
        user.profile_picture = None
        changed_fields.add("profile_picture")

    if "profile_picture" in updates and updates.get("profile_picture"):
        user.profile_picture = updates.get("profile_picture")
        changed_fields.add("profile_picture")

    if changed_fields:
        user.save(update_fields=sorted(changed_fields))

    return user


def change_user_password(*, organization, user, current_password: str, new_password: str):
    _assert_user_in_organization(organization=organization, user=user)

    if not current_password:
        raise UserServiceError("Field 'current_password' is required.")
    if not new_password:
        raise UserServiceError("Field 'new_password' is required.")
    if not user.check_password(current_password):
        raise UserServiceError("Current password is incorrect.")

    try:
        password_validation.validate_password(new_password, user=user)
    except DjangoValidationError as exc:
        raise UserServiceError("; ".join(exc.messages))

    user.set_password(new_password)
    user.save(update_fields=["password"])
    return user


def get_user_settings(*, organization, user):
    _assert_user_in_organization(organization=organization, user=user)
    return user


def update_user_settings(*, organization, user, updates: dict):
    _assert_user_in_organization(organization=organization, user=user)

    mutable = {
        "default_ticket_view",
        "default_ticket_sorting",
        "default_ticket_priority",
        "default_ticket_admin_id",
        "sla_reminder_threshold",
        "theme_preference",
        "accent_color",
        "language_preference",
        "timezone_preference",
        "date_format_preference",
    }
    unknown = set(updates.keys()) - mutable
    if unknown:
        raise UserServiceError(f"Unsupported settings fields: {', '.join(sorted(unknown))}.")

    changed_fields = set()
    if "default_ticket_view" in updates:
        user.default_ticket_view = str(updates.get("default_ticket_view") or "").strip() or user.default_ticket_view
        changed_fields.add("default_ticket_view")

    if "default_ticket_sorting" in updates:
        user.default_ticket_sorting = (
            str(updates.get("default_ticket_sorting") or "").strip() or user.default_ticket_sorting
        )
        changed_fields.add("default_ticket_sorting")

    if "default_ticket_priority" in updates:
        priority = str(updates.get("default_ticket_priority") or "").strip().lower()
        if priority not in {"low", "medium", "high", "urgent"}:
            raise UserServiceError("Field 'default_ticket_priority' is invalid.")
        user.default_ticket_priority = priority
        changed_fields.add("default_ticket_priority")

    if "default_ticket_admin_id" in updates:
        admin_id = updates.get("default_ticket_admin_id")
        if admin_id in {"", None}:
            user.default_ticket_admin = None
        else:
            admin_user = User.objects.filter(id=admin_id, organization=organization, role="admin").first()
            if not admin_user:
                raise UserServiceError("Default ticket admin was not found in the active organization.")
            user.default_ticket_admin = admin_user
        changed_fields.add("default_ticket_admin")

    if "sla_reminder_threshold" in updates:
        user.sla_reminder_threshold = _coerce_int(
            updates.get("sla_reminder_threshold"),
            field_name="sla_reminder_threshold",
            minimum=0,
            maximum=10080,
        )
        changed_fields.add("sla_reminder_threshold")

    if "theme_preference" in updates:
        theme = str(updates.get("theme_preference") or "").strip().lower()
        if theme not in {"light", "dark"}:
            raise UserServiceError("Field 'theme_preference' is invalid.")
        user.theme_preference = theme
        changed_fields.add("theme_preference")

    if "accent_color" in updates:
        accent_color = str(updates.get("accent_color") or "").strip()
        if not HEX_COLOR_RE.match(accent_color):
            raise UserServiceError("Field 'accent_color' must be a hex color like #1A2B3C.")
        user.accent_color = accent_color
        changed_fields.add("accent_color")

    if "language_preference" in updates:
        user.language_preference = str(updates.get("language_preference") or "").strip() or user.language_preference
        changed_fields.add("language_preference")

    if "timezone_preference" in updates:
        user.timezone_preference = str(updates.get("timezone_preference") or "").strip() or user.timezone_preference
        changed_fields.add("timezone_preference")

    if "date_format_preference" in updates:
        user.date_format_preference = (
            str(updates.get("date_format_preference") or "").strip() or user.date_format_preference
        )
        changed_fields.add("date_format_preference")

    if changed_fields:
        user.save(update_fields=sorted(changed_fields))

    return user
