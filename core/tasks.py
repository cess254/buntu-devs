import hashlib
import hmac
import json
from datetime import timedelta

import requests
from celery import shared_task
from django.utils import timezone

from .models import AutomationExecution
from .models import Comment
from .models import Ticket
from .models import User
from .models import WebhookEndpoint
from .models import WebhookDelivery
from .observability import record_celery_task


def _sign_payload(secret, payload):
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _run_ticket_actions(execution, ticket):
    actions = execution.rule.actions or {}
    results = {"applied": []}
    changed_fields = set()

    new_status = actions.get("set_status")
    if new_status:
        ticket.status = str(new_status)
        changed_fields.add("status")
        if new_status == "completed":
            ticket.resolved_at = timezone.now()
            changed_fields.add("resolved_at")
        results["applied"].append({"action": "set_status", "value": new_status})

    new_priority = actions.get("set_priority")
    if new_priority:
        ticket.priority = str(new_priority)
        changed_fields.add("priority")
        results["applied"].append({"action": "set_priority", "value": new_priority})

    assignee_id = actions.get("assign_to_user_id")
    if assignee_id:
        assignee = User.objects.filter(id=assignee_id, organization=execution.organization).first()
        if assignee:
            ticket.technician = assignee
            changed_fields.add("technician")
            results["applied"].append({"action": "assign_to_user_id", "value": assignee_id})
        else:
            results["applied"].append({"action": "assign_to_user_id", "error": "assignee_not_found"})

    add_comment = actions.get("add_comment")
    if add_comment:
        Comment.objects.create(
            ticket=ticket,
            user=execution.rule.created_by if execution.rule else None,
            content=str(add_comment),
            is_public=False,
        )
        results["applied"].append({"action": "add_comment"})

    webhook_id = actions.get("dispatch_webhook_id")
    if webhook_id:
        webhook = WebhookEndpoint.objects.filter(
            id=webhook_id,
            organization=execution.organization,
            is_active=True,
        ).first()
        if webhook:
            delivery = WebhookDelivery.objects.create(
                organization=execution.organization,
                webhook=webhook,
                event_type=execution.trigger_event or "automation.rule.executed",
                payload={
                    "execution_id": execution.id,
                    "rule_id": execution.rule_id,
                    "ticket_id": ticket.id,
                    "trigger_payload": execution.trigger_payload or {},
                },
                status="pending",
            )
            deliver_webhook.delay(delivery.id)
            results["applied"].append({"action": "dispatch_webhook_id", "delivery_id": delivery.id})
        else:
            results["applied"].append({"action": "dispatch_webhook_id", "error": "webhook_not_found"})

    if changed_fields:
        ticket.save(update_fields=sorted(changed_fields))

    return results


@shared_task(bind=True, autoretry_for=(requests.RequestException,), retry_backoff=True, retry_jitter=True, retry_kwargs={"max_retries": 5})
def deliver_webhook(self, delivery_id):
    delivery = WebhookDelivery.objects.select_related("webhook").filter(id=delivery_id).first()
    if not delivery:
        record_celery_task("deliver_webhook", "missing")
        return

    if delivery.status in {"success", "dead_letter"}:
        record_celery_task("deliver_webhook", "skipped")
        return

    webhook = delivery.webhook
    delivery.status = "retrying" if delivery.attempt > 0 else "pending"
    delivery.attempt += 1
    delivery.save(update_fields=["status", "attempt"])

    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Event": delivery.event_type,
        "X-Webhook-Signature": _sign_payload(webhook.signing_secret, delivery.payload),
    }

    try:
        response = requests.post(
            webhook.target_url,
            data=json.dumps(delivery.payload),
            headers=headers,
            timeout=webhook.timeout_seconds,
        )
        delivery.http_status = response.status_code
        if 200 <= response.status_code < 300:
            delivery.status = "success"
            delivery.delivered_at = timezone.now()
            delivery.next_retry_at = None
            delivery.error_message = ""
        else:
            delivery.status = "failed"
            delivery.error_message = f"HTTP {response.status_code}"
            if self.request.retries >= self.max_retries:
                delivery.status = "dead_letter"
        record_celery_task("deliver_webhook", delivery.status)
    except requests.RequestException as exc:
        delivery.status = "failed"
        delivery.error_message = str(exc)
        if self.request.retries >= self.max_retries:
            delivery.status = "dead_letter"
        else:
            delivery.next_retry_at = timezone.now() + timedelta(minutes=2)
            delivery.save(
                update_fields=["status", "error_message", "next_retry_at", "attempt", "http_status"]
            )
            record_celery_task("deliver_webhook", "retry")
            raise
        record_celery_task("deliver_webhook", delivery.status)

    delivery.save(
        update_fields=[
            "status",
            "http_status",
            "error_message",
            "delivered_at",
            "next_retry_at",
            "attempt",
        ]
    )


@shared_task(bind=True)
def execute_automation_rule(self, execution_id):
    execution = (
        AutomationExecution.objects.select_related("rule", "ticket", "organization")
        .filter(id=execution_id)
        .first()
    )
    if not execution:
        record_celery_task("execute_automation_rule", "missing")
        return

    if execution.status in {"success", "dead_letter"}:
        record_celery_task("execute_automation_rule", "skipped")
        return

    execution.status = "running"
    execution.started_at = timezone.now()
    execution.attempt += 1
    execution.save(update_fields=["status", "started_at", "attempt"])

    try:
        if execution.ticket and execution.rule and execution.rule.actions:
            ticket = Ticket.objects.filter(
                id=execution.ticket_id, organization=execution.organization
            ).first()
            if ticket:
                execution.action_results = _run_ticket_actions(execution, ticket)
            else:
                execution.action_results = {"error": "ticket_not_found"}

        execution.status = "success"
        execution.finished_at = timezone.now()
        execution.error_message = ""
        execution.save(update_fields=["status", "finished_at", "error_message", "action_results"])
        record_celery_task("execute_automation_rule", "success")
    except Exception as exc:
        execution.status = "failed"
        execution.error_message = str(exc)
        execution.finished_at = timezone.now()
        if execution.attempt >= 5:
            execution.status = "dead_letter"
        execution.save(update_fields=["status", "error_message", "finished_at"])
        record_celery_task("execute_automation_rule", execution.status)
        raise
