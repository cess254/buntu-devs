from core.models import Ticket
from core.models import TicketTransitionHistory


def list_tickets_for_org(organization, *, status=None, priority=None, limit=100):
    queryset = Ticket.objects.filter(organization=organization)
    if status:
        queryset = queryset.filter(status=status)
    if priority:
        queryset = queryset.filter(priority=priority)
    return queryset.order_by("-created_at")[:limit]


def transition_ticket(ticket, to_status, actor=None, reason="", trigger_type="api"):
    old_status = ticket.status
    ticket.status = to_status
    ticket.save(update_fields=["status"])
    TicketTransitionHistory.objects.create(
        organization=ticket.organization,
        ticket=ticket,
        from_status=old_status,
        to_status=to_status,
        triggered_by=actor,
        reason=reason,
        trigger_type=trigger_type,
    )
    return ticket

