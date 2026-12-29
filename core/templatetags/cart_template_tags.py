from django import template
from django.db.models import Sum
from core.models import Order

register = template.Library()


@register.filter
def cart_item_count(user):
    if not user.is_authenticated:
        return 0

    order = Order.objects.filter(user=user, ordered=False).first()
    if order is None:
        return 0

    return order.items.aggregate(total=Sum("quantity"))["total"] or 0
