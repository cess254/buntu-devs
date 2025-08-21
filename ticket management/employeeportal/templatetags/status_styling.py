from django import template
from core.models import TicketConfigurationProfile # Import TicketConfigurationProfile

register = template.Library()

@register.filter
def get_status_color(status):
    try:
        active_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
        if active_profile:
            return {
                'pending': active_profile.pending_color,
                'pending_approval': active_profile.pending_approval_color,
                'completed': active_profile.completed_color,
                'rejected': active_profile.rejected_color,
            }.get(status, '#6c757d')
        # Add specific color for 'overdue' if not part of main status choices
        if status == 'overdue':
            return '#FF4500' # Orange-red for overdue
        if status == 'not_overdue':
            return '#28a745' # Green for not overdue (matching Bootstrap success)
    except TicketConfigurationProfile.DoesNotExist:
        pass
    return '#6c757d' # Default to a neutral color if no active profile or error

@register.filter
def get_priority_color(priority):
    try:
        active_profile = TicketConfigurationProfile.objects.filter(is_active=True).first()
        if active_profile:
            return {
                'high': active_profile.high_priority_color,
                'medium': active_profile.medium_priority_color,
                'low': active_profile.low_priority_color,
            }.get(priority, '#6c757d')
    except TicketConfigurationProfile.DoesNotExist:
        pass
    return '#6c757d' # Default to a neutral color if no active profile or error
