# API V1 Endpoints

This document lists the API V1 endpoints added for legacy parity of profile, settings, notifications, and messaging flows.

All endpoints:
- require `Authorization: Bearer <access_token>`
- resolve tenant from JWT (`org_id`) and optional `X-Organization-ID` header
- enforce RBAC permissions
- return the standard response envelope:
  - success: `{ "request_id": "...", "data": { ... } }`
  - error: `{ "request_id": "...", "error": { "code": "...", "message": "..." } }`

## Users

### `GET /api/v1/users/me/`
Permission: `user.profile`

Response example:
```json
{
  "request_id": "req_123",
  "data": {
    "id": 12,
    "email": "employee@orgone.com",
    "first_name": "Grace",
    "last_name": "Hopper",
    "full_name": "Grace Hopper",
    "role": "employee",
    "organization_id": 1,
    "team_id": 3,
    "phone_number": "5551234",
    "specialization": "",
    "two_factor_enabled": true,
    "status": "active",
    "is_active": true,
    "date_joined": "2026-03-07T10:00:00+00:00",
    "last_login": "2026-03-07T10:05:00+00:00"
  }
}
```

### `PATCH /api/v1/users/me/`
Permission: `user.profile`

Request example:
```json
{
  "first_name": "Grace",
  "last_name": "Hopper",
  "phone_number": "5551234",
  "two_factor_enabled": true
}
```

### `POST /api/v1/users/change-password/`
Permission: `user.password.change`

Request example:
```json
{
  "current_password": "StrongPass123!",
  "new_password": "StrongPass123!#"
}
```

Response example:
```json
{
  "request_id": "req_124",
  "data": {
    "password_changed": true
  }
}
```

### `GET /api/v1/users/settings/`
Permission: `user.settings`

Response example:
```json
{
  "request_id": "req_125",
  "data": {
    "default_ticket_view": "open",
    "default_ticket_sorting": "newest",
    "default_ticket_priority": "medium",
    "default_ticket_admin_id": 8,
    "sla_reminder_threshold": 30,
    "theme_preference": "light",
    "accent_color": "#007bff",
    "language_preference": "en",
    "timezone_preference": "UTC",
    "date_format_preference": "Y-m-d"
  }
}
```

### `PATCH /api/v1/users/settings/`
Permission: `user.settings`

Request example:
```json
{
  "default_ticket_sorting": "oldest",
  "theme_preference": "dark",
  "accent_color": "#1A73E8",
  "timezone_preference": "Africa/Nairobi"
}
```

## Notifications

### `GET /api/v1/notifications/`
Permission: `notification.manage`

Query params:
- `unread_only=true|false`
- `limit=<int>`

Response example:
```json
{
  "request_id": "req_126",
  "data": {
    "results": [
      {
        "id": 91,
        "content": "Ticket #123 assigned to you",
        "url": "/employee/tickets/123/",
        "target_id": 123,
        "target_type": "ticket",
        "is_read": false,
        "created_at": "2026-03-07T10:15:00+00:00"
      }
    ],
    "unread_count": 1
  }
}
```

### `GET /api/v1/notifications/preferences/`
Permission: `notification.manage`

### `PATCH /api/v1/notifications/preferences/`
Permission: `notification.manage`

Request example:
```json
{
  "email_notifications_enabled": true,
  "email_new_ticket_assigned": true,
  "notify_on_assignment": true,
  "default_comment_visibility": "private"
}
```

### `POST /api/v1/notifications/{id}/read/`
Permission: `notification.manage`

### `POST /api/v1/notifications/mark-all-read/`
Permission: `notification.manage`

### `DELETE /api/v1/notifications/{id}/`
Permission: `notification.manage`

### `DELETE /api/v1/notifications/delete-all/`
Permission: `notification.manage`

## Messages

### `GET /api/v1/messages/`
Permission: `message.read`

Query params:
- `filter=all|sent|unread|received`
- `thread_id=<int>`
- `limit=<int>`

Response example:
```json
{
  "request_id": "req_127",
  "data": {
    "results": [
      {
        "id": 44,
        "thread_id": 9,
        "sender_id": 2,
        "sender_email": "admin@orgone.com",
        "recipient_id": 5,
        "recipient_email": "employee@orgone.com",
        "content": "Please check ticket #1.",
        "is_read": false,
        "created_at": "2026-03-07T10:20:00+00:00"
      }
    ],
    "unread_count": 1
  }
}
```

### `POST /api/v1/messages/`
Permission: `message.send`

Request example (direct message):
```json
{
  "recipient_id": 5,
  "content": "Please check ticket #1."
}
```

Request example (reply in thread):
```json
{
  "thread_id": 9,
  "content": "Received, working on it."
}
```

### `POST /api/v1/messages/mark-all-read/`
Permission: `message.read`

### `DELETE /api/v1/messages/{id}/`
Permission: `message.read`

### `DELETE /api/v1/messages/delete-all/`
Permission: `message.read`
