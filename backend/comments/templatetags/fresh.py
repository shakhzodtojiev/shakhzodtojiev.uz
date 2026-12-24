from django import template
from django.urls import reverse

from comments.models import Comment
from portfolio.models import Message

register = template.Library()


@register.simple_tag(takes_context=True)
def fresh(context):
    """Admin panel bosh sahifasi uchun: ko'rilmagan izoh va xabarlar soni, havolasi bilan."""
    user = context["request"].user
    rows = [
        ("comments.view_comment", Comment.objects.listed().filter(reviewed=False), "comments_comment", "reviewed", "yangi izoh"),
        ("portfolio.view_message", Message.objects.filter(is_read=False), "portfolio_message", "is_read", "o'qilmagan xabar"),
    ]
    return [
        {"count": count, "name": name, "url": f"{reverse(f'admin:{model}_changelist')}?{field}__exact=0"}
        for right, rows_of, model, field, name in rows
        if user.has_perm(right) and (count := rows_of.count())
    ]
