from django import template

register = template.Library()

@register.filter
def select_pinned_comments(comments):
    """
    Filters a list of comments to return only those that are pinned.
    """
    return [comment for comment in comments if comment.is_pinned]
