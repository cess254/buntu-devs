from dataclasses import dataclass
from typing import Any
from typing import Iterable
from typing import Optional

from django.db import transaction
from django.utils import timezone

from core.models import Comment
from core.models import Ticket
from core.models import TicketTransitionHistory
from core.models import WorkflowStatus
from core.models import WorkflowTransition


class TicketDomainError(Exception):
    pass


@dataclass
class TicketListFilters:
    status: Optional[str] = None
    priority: Optional[str] = None
    assignee_id: Optional[int] = None
    limit: int = 50


def _assert_organization_match(*, organization, obj, label: str):
    if not obj:
        return
    if getattr(obj, "organization_id", None) != organization.id:
        raise TicketDomainError(f"{label} does not belong to the active organization.")


def list_tickets_for_organization(organization, filters: TicketListFilters | None = None):
    filters = filters or TicketListFilters()
    queryset = Ticket.objects.filter(organization=organization).select_related("client", "technician")

    if filters.status:
        queryset = queryset.filter(status=filters.status)
    if filters.priority:
        queryset = queryset.filter(priority=filters.priority)
    if filters.assignee_id:
        queryset = queryset.filter(technician_id=filters.assignee_id)

    return queryset.order_by("-created_at")[: max(1, min(filters.limit, 200))]


def create_ticket(
    *,
    organization,
    creator,
    title: str,
    description: str,
    priority: str,
    client,
    technician=None,
    deadline=None,
    team=None,
):
    _assert_organization_match(organization=organization, obj=creator, label="Creator")
    _assert_organization_match(organization=organization, obj=client, label="Client")
    if technician:
        _assert_organization_match(organization=organization, obj=technician, label="Technician")

    with transaction.atomic():
        ticket = Ticket.objects.create(
            organization=organization,
            team=team,
            title=title,
            description=description,
            priority=priority,
            client=client,
            technician=technician,
            creator=creator,
            deadline=deadline,
            status="pending",
        )
    return ticket


def _record_transition(organization, ticket, from_status: str, to_status: str, actor=None, reason: str = "", trigger_type: str = "api"):
    if from_status == to_status:
        return None
    return TicketTransitionHistory.objects.create(
        organization=organization,
        ticket=ticket,
        from_status=from_status,
        to_status=to_status,
        trigger_type=trigger_type,
        triggered_by=actor,
        reason=reason,
    )


def bulk_update_tickets(*, organization, actor, ticket_ids: Iterable[int], updates: dict[str, Any], technician=None):
    tickets = list(Ticket.objects.filter(organization=organization, id__in=ticket_ids))
    if not tickets:
        return []
    if technician:
        _assert_organization_match(organization=organization, obj=technician, label="Technician")

    with transaction.atomic():
        for ticket in tickets:
            old_status = ticket.status
            changed_fields: set[str] = set()

            if "status" in updates:
                ticket.status = updates["status"]
                changed_fields.add("status")
                if updates["status"] == "completed":
                    ticket.resolved_at = timezone.now()
                    changed_fields.add("resolved_at")

            if "priority" in updates:
                ticket.priority = updates["priority"]
                changed_fields.add("priority")

            if "technician_id" in updates:
                ticket.technician = technician
                changed_fields.add("technician")

            if changed_fields:
                ticket.save(update_fields=sorted(changed_fields))

            _record_transition(
                organization,
                ticket,
                from_status=old_status,
                to_status=ticket.status,
                actor=actor,
                reason="PATCH /tickets (bulk)",
                trigger_type="api",
            )

    return tickets


def update_ticket(*, organization, actor, ticket, updates: dict[str, Any], technician=None):
    _assert_organization_match(organization=organization, obj=ticket, label="Ticket")
    if technician:
        _assert_organization_match(organization=organization, obj=technician, label="Technician")

    old_status = ticket.status
    changed_fields: set[str] = set()

    if "title" in updates:
        ticket.title = updates["title"]
        changed_fields.add("title")

    if "description" in updates:
        ticket.description = updates["description"]
        changed_fields.add("description")

    if "priority" in updates:
        ticket.priority = updates["priority"]
        changed_fields.add("priority")

    if "deadline" in updates:
        ticket.deadline = updates["deadline"]
        changed_fields.add("deadline")

    if "technician_id" in updates:
        ticket.technician = technician
        changed_fields.add("technician")

    if "status" in updates:
        ticket.status = updates["status"]
        changed_fields.add("status")
        if updates["status"] == "completed":
            ticket.resolved_at = timezone.now()
            changed_fields.add("resolved_at")

    with transaction.atomic():
        if changed_fields:
            ticket.save(update_fields=sorted(changed_fields))

        _record_transition(
            organization,
            ticket,
            from_status=old_status,
            to_status=ticket.status,
            actor=actor,
            reason="PATCH /tickets/{id}",
            trigger_type="api",
        )

    return ticket


def assert_transition_allowed(*, organization, ticket, to_status: str):
    _assert_organization_match(organization=organization, obj=ticket, label="Ticket")
    if ticket.status == to_status:
        raise TicketDomainError("Ticket is already in the requested status.")

    from_status_obj = WorkflowStatus.objects.filter(organization=organization, code=ticket.status).first()
    to_status_obj = WorkflowStatus.objects.filter(organization=organization, code=to_status).first()
    has_workflow = WorkflowStatus.objects.filter(organization=organization).exists()

    if not has_workflow:
        return

    if not to_status_obj:
        raise TicketDomainError("Target status not configured in workflow.")

    if from_status_obj and not WorkflowTransition.objects.filter(
        organization=organization,
        from_status=from_status_obj,
        to_status=to_status_obj,
        is_active=True,
    ).exists():
        raise TicketDomainError("Transition not allowed by workflow rules.")


def transition_ticket(*, organization, actor, ticket, to_status: str, reason: str = ""):
    _assert_organization_match(organization=organization, obj=ticket, label="Ticket")
    assert_transition_allowed(organization=organization, ticket=ticket, to_status=to_status)

    old_status = ticket.status
    with transaction.atomic():
        ticket.status = to_status
        if to_status == "completed":
            ticket.resolved_at = timezone.now()
            ticket.save(update_fields=["status", "resolved_at"])
        else:
            ticket.save(update_fields=["status"])

        transition = _record_transition(
            organization,
            ticket,
            from_status=old_status,
            to_status=to_status,
            actor=actor,
            reason=reason,
            trigger_type="api",
        )

    return ticket, transition, old_status


def list_ticket_comments(ticket, *, organization, limit: int = 500):
    _assert_organization_match(organization=organization, obj=ticket, label="Ticket")
    return (
        Comment.objects.filter(ticket=ticket, ticket__organization=organization)
        .select_related("user", "client")
        .order_by("created_at")[: max(1, min(limit, 1000))]
    )


def create_ticket_comment(*, organization, ticket, user, content: str, visibility: str):
    _assert_organization_match(organization=organization, obj=ticket, label="Ticket")
    _assert_organization_match(organization=organization, obj=user, label="User")
    return Comment.objects.create(
        ticket=ticket,
        content=content,
        user=user,
        is_public=(visibility == "public"),
    )
