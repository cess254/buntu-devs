from django import template
from core.models import TicketConfigurationProfile

register = template.Library()

@register.simple_tag(takes_context=True)
def get_status_color(context, status):
    active_profile = context.get('active_ticket_profile')
    if not active_profile:
        # Fallback colors if no profile is active
        return {
            'pending': '#FFA500',
            'pending_approval': '#ADD8E6',
            'completed': '#008000',
            'rejected': '#FF0000',
        }.get(status, '#6c757d') # Default to a neutral color

    return {
        'pending': active_profile.pending_color,
        'pending_approval': active_profile.pending_approval_color,
        'completed': active_profile.completed_color,
        'rejected': active_profile.rejected_color,
    }.get(status, '#6c757d')
