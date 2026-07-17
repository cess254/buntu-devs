from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def ticket_group_name(organization_id, ticket_id):
    return f"ticket_{organization_id}_{ticket_id}"


def broadcast_ticket_event(organization_id, ticket_id, event_type, payload):
    channel_layer = get_channel_layer()
    if not channel_layer:
        return

    try:
        async_to_sync(channel_layer.group_send)(
            ticket_group_name(organization_id, ticket_id),
            {
                "type": "ticket_event",
                "payload": {
                    "event_type": event_type,
                    "ticket_id": ticket_id,
                    "payload": payload,
                },
            },
        )
    except Exception:
        # Realtime fanout must not break core transactional flows.
        return
