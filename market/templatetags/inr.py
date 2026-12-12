"""Custom template filters used by Django HTML pages."""

# Django's template library lets templates call filters such as `|inr`.
from django import template
from decimal import Decimal

# Register custom template filters so HTML can use them after `{% load inr %}`.
register = template.Library()


@register.filter
def storage_label(value):
    """Display storage at or above 1 TB in TB, otherwise in GB."""
    if value in (None, ""):
        return "Not listed"
    size = Decimal(str(value))
    if size >= 1000:
        terabytes = size / 1000
        return f"{terabytes.normalize()} TB"
    return f"{size.normalize()} GB"


@register.filter
def inr(value):
    """Show a number the Indian way: 1234567 -> 12,34,567."""
    # Leave blank or non-numeric values as they were instead of raising an error.
    try:
        number = str(int(value))
    except (TypeError, ValueError):
        return value
    if len(number) <= 3:
        return number
    # Indian grouping keeps the last three digits together, then groups by two.
    head, tail = number[:-3], number[-3:]
    parts = []
    while len(head) > 2:
        # Take two digits from the right and put that group before earlier groups.
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])
