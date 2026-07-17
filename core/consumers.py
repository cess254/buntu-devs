from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from core.models import Ticket
from core.realtime import ticket_group_name
from core.services.rbac import has_permission
from core.services.tenant import resolve_user_organization
from core.services.tenant import TenantResolutionError


@database_sync_to_async
def _authorize_stream(user, ticket_id):
    try:
        organization = resolve_user_organization(user)
    except TenantResolutionError:
        return False, None

    if not has_permission(user, "ticket.read", organization=organization):
        return False, None

    ticket_exists = Ticket.objects.filter(id=ticket_id, organization=organization).exists()
    if not ticket_exists:
        return False, None

    return True, organization.id


class TicketStreamConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        if not user or user.is_anonymous:
            await self.close(code=4001)
            return

        self.ticket_id = int(self.scope["url_route"]["kwargs"]["ticket_id"])
        allowed, organization_id = await _authorize_stream(user, self.ticket_id)
        if not allowed:
            await self.close(code=4003)
            return

        self.group_name = ticket_group_name(organization_id, self.ticket_id)
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        # Server-originated updates only for now.
        return

    async def ticket_event(self, event):
        await self.send_json(event["payload"])
