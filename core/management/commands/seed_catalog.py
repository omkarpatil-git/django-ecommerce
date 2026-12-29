"""Create a local demo catalogue with ten products in each store category."""

from html import escape
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from core.models import Category, Item


CATALOG = [
    {
        "title": "Shirts & Blouses",
        "slug": "shirts-blouses",
        "description": "Everyday shirts and polished blouses for casual, office and smart-casual outfits.",
        "art": "shirt",
        "products": [
            ("Classic Oxford Shirt", 42, "Crisp cotton with a tailored shape.", "classic cotton oxford shirt, formal office wear, smart casual, breathable everyday styling"),
            ("Linen Everyday Shirt", 38, "Lightweight linen for warm days.", "breathable linen shirt, summer travel, relaxed fit, lightweight everyday comfort"),
            ("Satin Button Blouse", 46, "A smooth finish for elevated looks.", "satin blouse, evening style, soft smooth fabric, party and occasion wear"),
            ("Striped Poplin Shirt", 35, "A fresh striped essential.", "striped poplin shirt, crisp cotton, casual weekend and office wear, classic style"),
            ("Relaxed Fit Shirt", 39, "An easy layer for everyday outfits.", "relaxed overshirt, versatile everyday style, casual comfort, weekend layering"),
            ("Peter Pan Collar Blouse", 44, "A refined blouse with a soft collar.", "collared blouse, elegant feminine office wear, smart casual, classic minimal styling"),
            ("Floral Print Blouse", 41, "A colourful pick for bright days.", "floral print blouse, spring summer, lightweight breathable fabric, vacation style"),
            ("Tailored Office Shirt", 49, "A clean silhouette for workdays.", "tailored formal office shirt, structured smart workwear, polished professional style"),
            ("Ruffle Sleeve Blouse", 43, "Soft details with a relaxed shape.", "ruffle sleeve blouse, occasion style, feminine detail, party and weekend outfit"),
            ("Chambray Casual Shirt", 37, "A versatile cotton-blend staple.", "chambray casual shirt, soft denim look, everyday relaxed travel wear"),
        ],
    },
    {
        "title": "T-Shirts",
        "slug": "t-shirts",
        "description": "Comfort-first tees for relaxed everyday wear, active days and streetwear outfits.",
        "art": "tee",
        "products": [
            ("Essential Cotton Tee", 18, "A soft, reliable everyday tee.", "minimal cotton t shirt, casual daily wear, breathable soft fabric, clean classic style"),
            ("Oversized Graphic Tee", 26, "A relaxed fit with a bold graphic.", "oversized streetwear graphic tee, relaxed fit, weekend casual fashion"),
            ("Ribbed Crewneck T-Shirt", 22, "Textured comfort in a classic cut.", "ribbed crewneck t shirt, minimal everyday style, soft stretch cotton"),
            ("Minimal Pocket Tee", 20, "Simple design with a useful detail.", "minimal pocket t shirt, clean casual style, lightweight cotton everyday wear"),
            ("Vintage Wash Tee", 25, "A lived-in look from day one.", "vintage washed t shirt, relaxed street style, casual weekend outfit"),
            ("Performance Active Tee", 29, "Lightweight support for active days.", "performance active sports tee, workout training running, moisture wicking lightweight fabric"),
            ("Striped Everyday Tee", 21, "An easy classic with subtle stripes.", "striped casual t shirt, everyday breathable cotton, timeless minimal style"),
            ("Heavyweight Boxy Tee", 28, "A structured tee with a boxy shape.", "heavyweight oversized boxy t shirt, streetwear, structured cotton casual style"),
            ("V-Neck Soft Tee", 19, "A soft tee with a flattering neckline.", "soft v neck t shirt, lightweight comfortable everyday basic"),
            ("Organic Cotton Tee", 24, "A responsible staple in soft cotton.", "organic cotton t shirt, breathable minimal casual basic, comfortable everyday wear"),
        ],
    },
    {
        "title": "Skirts",
        "slug": "skirts",
        "description": "Easy-to-style skirts, from casual denim and summer linen to polished evening pieces.",
        "art": "skirt",
        "products": [
            ("A-Line Midi Skirt", 36, "A versatile shape for day-to-night outfits.", "a line midi skirt, classic smart casual office and everyday wear"),
            ("Pleated Tennis Skirt", 32, "A sporty silhouette with movement.", "pleated tennis skirt, active sporty casual outfit, lightweight stretch"),
            ("Denim Mini Skirt", 34, "A casual staple with a timeless finish.", "denim mini skirt, casual weekend streetwear, classic everyday style"),
            ("Satin Slip Skirt", 45, "A fluid skirt for elevated occasions.", "satin slip skirt, elegant evening party occasion wear, smooth fabric"),
            ("Wrap-Front Midi Skirt", 39, "An adjustable wrap-inspired fit.", "wrap front midi skirt, breathable relaxed summer smart casual style"),
            ("Floral Tiered Skirt", 37, "A light, playful piece for sunny days.", "floral tiered skirt, summer vacation lightweight feminine style"),
            ("High-Waist Pencil Skirt", 42, "A tailored option for workwear.", "high waist pencil skirt, formal office workwear, structured elegant look"),
            ("Linen Summer Skirt", 35, "Breathable linen for warm weather.", "linen summer skirt, lightweight breathable vacation casual style"),
            ("Corduroy Mini Skirt", 33, "A textured pick for cooler days.", "corduroy mini skirt, casual autumn weekend outfit, textured fabric"),
            ("Classic Maxi Skirt", 40, "An easy maxi for versatile styling.", "classic maxi skirt, relaxed everyday travel summer style"),
        ],
    },
    {
        "title": "Hoodies & Sweatshirts",
        "slug": "hoodies-sweatshirts",
        "description": "Relaxed layers and warm essentials for travel, casual outfits and cool-weather comfort.",
        "art": "hoodie",
        "products": [
            ("Everyday Fleece Hoodie", 48, "Soft fleece for daily comfort.", "fleece hoodie, warm casual everyday comfort, relaxed weekend layer"),
            ("Minimal Zip Hoodie", 52, "A clean zip layer for easy styling.", "minimal zip hoodie, lightweight travel layer, clean casual design"),
            ("Oversized Pullover Hoodie", 55, "A roomy fit for relaxed days.", "oversized pullover hoodie, streetwear, relaxed fit, soft casual comfort"),
            ("Graphic Streetwear Sweatshirt", 50, "A bold graphic on a soft base.", "graphic streetwear sweatshirt, casual urban style, relaxed fit"),
            ("Lightweight Travel Hoodie", 46, "An easy layer to pack and go.", "lightweight travel hoodie, versatile layering, comfortable weekend wear"),
            ("Cropped Comfort Hoodie", 44, "A modern cropped fit with soft feel.", "cropped hoodie, relaxed casual comfort, modern everyday street style"),
            ("Classic Crew Sweatshirt", 42, "A timeless crewneck for daily wear.", "classic crew sweatshirt, minimal casual everyday comfort, warm cotton blend"),
            ("Tech-Fleece Hoodie", 62, "A streamlined layer for active routines.", "tech fleece hoodie, active training, performance lightweight warm layer"),
            ("Colorblock Hoodie", 53, "A sporty layer with colour contrast.", "colorblock hoodie, sporty streetwear, casual weekend outfit"),
            ("Relaxed Lounge Sweatshirt", 39, "A comfortable layer for downtime.", "relaxed lounge sweatshirt, soft comfortable casual home and travel wear"),
        ],
    },
    {
        "title": "Dresses",
        "slug": "dresses",
        "description": "Day dresses, occasion pieces and versatile silhouettes for work, weekends and events.",
        "art": "dress",
        "products": [
            ("Floral Day Dress", 48, "A light dress for bright days.", "floral day dress, summer lightweight breathable vacation casual"),
            ("Classic Black Dress", 65, "A versatile piece for evening plans.", "classic black dress, minimal elegant evening party formal occasion wear"),
            ("Linen Shirt Dress", 58, "A breathable shirt dress with an easy fit.", "linen shirt dress, breathable summer office and travel casual wear"),
            ("Wrap Midi Dress", 56, "An adjustable silhouette for day or night.", "wrap midi dress, elegant occasion office smart casual"),
            ("Evening Satin Dress", 78, "A smooth satin finish for special occasions.", "evening satin dress, party occasion formal elegant smooth fabric"),
            ("Summer Sundress", 42, "A relaxed sundress for warm weather.", "summer sundress, lightweight vacation breathable casual outfit"),
            ("Knit Bodycon Dress", 59, "A soft knit with a clean silhouette.", "knit bodycon dress, evening minimal smart casual stretch fabric"),
            ("Pleated Midi Dress", 68, "A fluid pleated dress for occasions.", "pleated midi dress, elegant formal occasion wear"),
            ("Denim Pinafore Dress", 52, "A casual layer for everyday styling.", "denim pinafore dress, casual everyday layering weekend style"),
            ("Maxi Occasion Dress", 82, "A statement maxi for events.", "maxi occasion dress, formal party evening statement style"),
        ],
    },
    {
        "title": "Bags",
        "slug": "bags",
        "description": "Everyday carry, work bags, travel bags and compact accessories for life on the move.",
        "art": "bag",
        "products": [
            ("Everyday Canvas Tote", 28, "A practical tote for everyday essentials.", "canvas tote bag, everyday casual lightweight shopping carry"),
            ("Structured Mini Tote", 44, "A compact structured bag for outings.", "structured mini tote, minimal elegant casual occasion handbag"),
            ("Weekend Travel Duffel", 72, "A roomy bag for short trips.", "weekend travel duffel, spacious lightweight utility overnight bag"),
            ("Crossbody Sling Bag", 39, "Hands-free carry for busy days.", "crossbody sling bag, compact travel everyday utility hands free"),
            ("Classic Leather Satchel", 88, "A polished satchel for work and weekends.", "classic leather satchel, formal office workwear elegant bag"),
            ("Quilted Shoulder Bag", 64, "A soft quilted finish for evening plans.", "quilted shoulder bag, evening party elegant accessory"),
            ("Laptop Work Tote", 76, "A work-ready tote with laptop space.", "laptop work tote, office professional workwear spacious everyday bag"),
            ("Compact Evening Clutch", 49, "A small clutch for special occasions.", "compact evening clutch, party formal occasion accessory"),
            ("Utility Backpack", 68, "A versatile pack for travel and daily use.", "utility backpack, travel school everyday lightweight functional bag"),
            ("Woven Market Bag", 34, "A light woven bag for relaxed days.", "woven market bag, summer vacation casual lightweight shopping tote"),
        ],
    },
    {
        "title": "Watches",
        "slug": "watches",
        "description": "Minimal, classic and sport-inspired watches for everyday and occasion styling.",
        "art": "watch",
        "products": [
            ("Minimal Steel Watch", 92, "A clean dial with a steel finish.", "minimal steel watch, classic clean formal office everyday accessory"),
            ("Classic Leather Watch", 86, "A timeless dial on a leather strap.", "classic leather watch, elegant formal office and everyday style"),
            ("Sport Chronograph Watch", 115, "A sporty chronograph for active days.", "sport chronograph watch, active athletic outdoor performance"),
            ("Rose Gold Mesh Watch", 105, "A refined mesh finish for occasions.", "rose gold mesh watch, elegant party occasion formal accessory"),
            ("Digital Active Watch", 78, "A practical digital watch for movement.", "digital active watch, sports training workout everyday utility"),
            ("Silver Dial Dress Watch", 98, "A polished option for smarter outfits.", "silver dial dress watch, formal office minimal elegant accessory"),
            ("Everyday Black Watch", 82, "An understated black everyday watch.", "everyday black watch, minimal casual versatile clean style"),
            ("Minimal Square Watch", 90, "A modern square dial with simple details.", "minimal square watch, modern classic clean everyday accessory"),
            ("Two-Tone Bracelet Watch", 110, "A two-tone bracelet with a polished look.", "two tone bracelet watch, elegant party formal occasion"),
            ("Outdoor Field Watch", 104, "A durable look for outdoor routines.", "outdoor field watch, travel active utility casual style"),
        ],
    },
]

PALETTE = ["#d9b6a5", "#aec7ba", "#c6b9d8", "#e1c88d", "#b5c8d9", "#d6a9ae", "#c0c5a4", "#d9c4ac", "#a9bdc7", "#d3b0c9"]


def product_svg(title, art, accent, category_name):
    title = escape(title)
    category_name = escape(category_name.upper())
    illustrations = {
        "shirt": '<path d="M230 195 L292 155 L348 155 L410 195 L475 245 L430 315 L390 280 L390 530 L250 530 L250 280 L210 315 L165 245 Z" fill="{a}" stroke="#5a514b" stroke-width="8" stroke-linejoin="round"/><path d="M292 155 Q320 220 348 155" fill="none" stroke="#5a514b" stroke-width="8"/><path d="M320 210 L320 500" stroke="#fff" stroke-width="5" stroke-dasharray="3 22"/>',
        "tee": '<path d="M230 195 L290 160 L350 160 L410 195 L475 250 L425 315 L390 280 L390 520 L250 520 L250 280 L215 315 L165 250 Z" fill="{a}" stroke="#5a514b" stroke-width="8" stroke-linejoin="round"/><path d="M290 160 Q320 215 350 160" fill="none" stroke="#5a514b" stroke-width="8"/>',
        "skirt": '<path d="M265 180 L375 180 L420 525 L220 525 Z" fill="{a}" stroke="#5a514b" stroke-width="8" stroke-linejoin="round"/><path d="M265 220 L375 220 M275 185 L290 520 M320 185 L320 520 M365 185 L350 520" stroke="#fff" stroke-width="5" opacity=".65"/>',
        "hoodie": '<path d="M245 225 Q240 175 320 150 Q400 175 395 225 L455 265 L420 350 L390 325 L390 530 L250 530 L250 325 L220 350 L185 265 Z" fill="{a}" stroke="#5a514b" stroke-width="8" stroke-linejoin="round"/><path d="M275 225 Q320 280 365 225" fill="none" stroke="#5a514b" stroke-width="8"/><path d="M285 395 Q320 425 355 395 L365 445 L275 445 Z" fill="none" stroke="#5a514b" stroke-width="6"/>',
        "dress": '<path d="M285 165 L355 165 L385 245 L445 540 L195 540 L255 245 Z" fill="{a}" stroke="#5a514b" stroke-width="8" stroke-linejoin="round"/><path d="M285 165 Q320 220 355 165" fill="none" stroke="#5a514b" stroke-width="8"/><path d="M255 275 L385 275" stroke="#fff" stroke-width="5" opacity=".7"/>',
        "bag": '<path d="M205 285 Q205 250 245 250 L395 250 Q435 250 435 285 L455 520 Q455 550 420 550 L220 550 Q185 550 185 520 Z" fill="{a}" stroke="#5a514b" stroke-width="8"/><path d="M255 260 Q255 145 320 145 Q385 145 385 260" fill="none" stroke="#5a514b" stroke-width="13"/><path d="M245 340 L395 340" stroke="#fff" stroke-width="5" opacity=".75"/>',
        "watch": '<rect x="275" y="100" width="90" height="500" rx="35" fill="{a}" stroke="#5a514b" stroke-width="8"/><circle cx="320" cy="350" r="112" fill="#f5f0e8" stroke="#5a514b" stroke-width="13"/><circle cx="320" cy="350" r="8" fill="#5a514b"/><path d="M320 350 L320 275 M320 350 L375 375" stroke="#5a514b" stroke-width="9" stroke-linecap="round"/><circle cx="320" cy="350" r="83" fill="none" stroke="#9d9a8f" stroke-width="2"/>',
    }
    drawing = illustrations[art].format(a=accent)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 760" role="img" aria-label="{title}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f8f7f1"/><stop offset="1" stop-color="#e7eee8"/></linearGradient><filter id="shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="18" stdDeviation="14" flood-color="#32443c" flood-opacity=".15"/></filter></defs>
<rect width="640" height="760" fill="url(#bg)"/><circle cx="500" cy="155" r="110" fill="{accent}" opacity=".23"/><circle cx="110" cy="520" r="95" fill="#fff" opacity=".55"/><g filter="url(#shadow)">{drawing}</g>
<path d="M60 625 H580" stroke="#b8c8bd" stroke-width="2"/><text x="60" y="665" fill="#6e8477" font-family="Arial,sans-serif" font-size="15" letter-spacing="4">{category_name}</text><text x="60" y="710" fill="#20362d" font-family="Arial,sans-serif" font-size="25" font-weight="700">{title}</text>
</svg>'''


def write_svg(relative_path, content):
    destination = Path(settings.MEDIA_ROOT) / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        destination.write_text(content, encoding="utf-8")


class Command(BaseCommand):
    help = "Create seven demo categories and at least ten products in each category."

    def handle(self, *args, **options):
        created_categories = 0
        created_products = 0
        for category_data in CATALOG:
            category_image = f"catalog/categories/{category_data['slug']}.svg"
            write_svg(
                category_image,
                product_svg(category_data["title"], category_data["art"], PALETTE[1], category_data["title"]),
            )
            category, category_created = Category.objects.get_or_create(
                slug=category_data["slug"],
                defaults={
                    "title": category_data["title"],
                    "description": category_data["description"],
                    "image": category_image,
                    "is_active": True,
                },
            )
            if category_created:
                created_categories += 1
            changed = False
            if not category.image:
                category.image = category_image
                changed = True
            if not category.description:
                category.description = category_data["description"]
                changed = True
            if not category.is_active:
                category.is_active = True
                changed = True
            if changed:
                category.save()

            for index, (title, price, short_description, long_description) in enumerate(category_data["products"]):
                product_slug = slugify(title)
                image_path = f"catalog/products/{product_slug}.svg"
                accent = PALETTE[index % len(PALETTE)]
                write_svg(image_path, product_svg(title, category_data["art"], accent, category_data["title"]))
                label = ("N", "S", "P")[index % 3]
                discount = round(price * 0.85, 2) if label == "S" else None
                _, product_created = Item.objects.get_or_create(
                    slug=product_slug,
                    defaults={
                        "title": title,
                        "price": price,
                        "discount_price": discount,
                        "category": category,
                        "label": label,
                        "stock_no": f"{category_data['slug'][:3].upper()}-{index + 1:03d}",
                        "description_short": short_description[:50],
                        "description_long": long_description,
                        "image": image_path,
                        "is_active": True,
                    },
                )
                if product_created:
                    created_products += 1

        self.stdout.write(self.style.SUCCESS(
            f"Catalogue ready: {created_categories} categories created, "
            f"{created_products} products created. Ten products are provided per seeded category."
        ))
