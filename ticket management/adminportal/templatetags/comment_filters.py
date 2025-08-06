from django import template

register = template.Library()

# The can_comment filter is no longer needed as the role-based comment settings have been removed.
