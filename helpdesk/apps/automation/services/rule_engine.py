import hashlib
import json

from core.models import AutomationExecution
from core.models import AutomationRule
from core.tasks import execute_automation_rule


SUPPORTED_TRIGGERS = {
    "ticket.created",
    "ticket.updated",
    "ticket.transitioned",
    "ticket.comment_added",
}


def _hash_payload(payload):
    return hashlib.sha256(
        json.dumps(payload or {}, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:24]


def _matches_ticket_conditions(rule, ticket):
    conditions = (rule.conditions or {}).get("ticket", {})
    if not conditions or ticket is None:
        return True

    for field_name, expected in conditions.items():
        actual = getattr(ticket, field_name, None)
        if isinstance(expected, dict):
            if "eq" in expected and actual != expected["eq"]:
                return False
            if "in" in expected and actual not in expected["in"]:
                return False
            if "not_in" in expected and actual in expected["not_in"]:
                return False
            continue

        if isinstance(expected, list):
            if actual not in expected:
                return False
            continue

        if actual != expected:
            return False

    return True


def _matches_payload_conditions(rule, payload):
    conditions = (rule.conditions or {}).get("payload", {})
    if not conditions:
        return True

    payload = payload or {}
    for field_name, expected in conditions.items():
        actual = payload.get(field_name)
        if isinstance(expected, list):
            if actual not in expected:
                return False
            continue
        if actual != expected:
            return False

    return True


def enqueue_rule_execution(rule, ticket=None, trigger_event="", trigger_payload=None, idempotency_key=None):
    trigger_payload = trigger_payload or {}
    execution = AutomationExecution.objects.create(
        organization=rule.organization,
        rule=rule,
        ticket=ticket,
        trigger_event=trigger_event or rule.trigger,
        trigger_payload=trigger_payload,
        status="pending",
        idempotency_key=idempotency_key,
    )
    execute_automation_rule.delay(execution.id)
    return execution


def enqueue_triggered_rules(*, organization, trigger, ticket=None, payload=None):
    if trigger not in SUPPORTED_TRIGGERS:
        return []

    payload = payload or {}
    rules = (
        AutomationRule.objects.filter(
            organization=organization,
            trigger=trigger,
            is_active=True,
        )
        .order_by("id")[:200]
    )

    executions = []
    for rule in rules:
        if not _matches_ticket_conditions(rule, ticket):
            continue
        if not _matches_payload_conditions(rule, payload):
            continue

        idempotency_key = f"{organization.id}:{rule.id}:{trigger}:{getattr(ticket, 'id', 'none')}:{_hash_payload(payload)}"
        existing = AutomationExecution.objects.filter(
            organization=organization,
            idempotency_key=idempotency_key,
        ).exists()
        if existing:
            continue

        execution = enqueue_rule_execution(
            rule,
            ticket=ticket,
            trigger_event=trigger,
            trigger_payload=payload,
            idempotency_key=idempotency_key,
        )
        executions.append(execution)

    return executions
