from django import template
from django.utils.html import format_html, format_html_join
from django.utils.safestring import mark_safe

from core.models import Category

register = template.Library()


@register.simple_tag
def categories():
    items = Category.objects.filter(is_active=True).order_by('title')
    items_li = ""
    for i in items:
        items_li += """<li><a href="/category/{}">{}</a></li>""".format(i.slug, i.title)
    return mark_safe(items_li)

@register.simple_tag
def categories_mobile():
    items = Category.objects.filter(is_active=True).order_by('title')
    items_li = ""
    for i in items:
        items_li += """<li class="item-menu-mobile"><a href="/category/{}">{}</a></li>""".format(i.slug, i.title)
    return mark_safe(items_li)


@register.simple_tag
def categories_li_a():
    items = Category.objects.filter(is_active=True).order_by('title')
    items_li_a = ""
    for i in items:
        items_li_a += """<li class="p-t-4"><a href="/category/{}" class="s-text13">{}</a></li>""".format(i.slug,
                                                                                                         i.title)
    return mark_safe(items_li_a)


@register.simple_tag
def categories_div():
    """Render responsive homepage category cards with a clear Shop action."""
    items = Category.objects.filter(is_active=True).order_by('title')
    cards = []

    for category in items:
        try:
            image_url = category.image.url if category.image else ""
        except (ValueError, OSError):
            image_url = ""

        if image_url:
            image_markup = format_html(
                '<img class="store-category-card__image" src="{}" alt="{}" loading="lazy">',
                image_url,
                category.title,
            )
        else:
            image_markup = format_html(
                '<span class="store-category-card__image store-category-card__image--empty" '
                'role="img" aria-label="{}"></span>',
                category.title,
            )

        card_markup = format_html(
            '<div class="col-12 col-sm-6 col-lg-4 category-card-column">'
            '<a class="store-category-card" href="{}" aria-label="Shop {}">'
            '{}'
            '<span class="store-category-card__shade" aria-hidden="true"></span>'
            '<span class="store-category-card__content">'
            '<span class="store-category-card__title">{}</span>'
            '<span class="store-category-card__button">Shop '
            '<span aria-hidden="true">&rarr;</span></span>'
            '</span></a></div>',
            category.get_absolute_url(),
            category.title,
            image_markup,
            category.title,
        )
        cards.append(card_markup)

    return format_html_join("\n", "{}", ((card,) for card in cards))
