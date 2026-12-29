from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from core.models import BillingAddress, Category, Item, Order, OrderItem


class ShopperDashboardTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="omkar", email="omkar@example.test", password="TestPassword123!"
        )
        self.category = Category.objects.create(
            title="Shirts & Blouses",
            slug="shirts-blouses",
            description="Polished shirts and blouses for work and everyday wear.",
            image="catalog/categories/shirts-blouses.svg",
        )
        self.office_shirt = Item.objects.create(
            title="Tailored Office Shirt", price=49, category=self.category, label="N",
            slug="tailored-office-shirt", stock_no="SHI-001",
            description_short="A clean silhouette for workdays.",
            description_long="Tailored formal office shirt with a structured smart workwear fit.",
            image="catalog/products/tailored-office-shirt.svg",
            is_active=True,
        )
        self.casual_shirt = Item.objects.create(
            title="Relaxed Weekend Shirt", price=35, category=self.category, label="N",
            slug="relaxed-weekend-shirt", stock_no="SHI-002",
            description_short="An easy layer for weekends.",
            description_long="Relaxed casual weekend shirt for everyday comfort.",
            image="catalog/products/relaxed-weekend-shirt.svg",
            is_active=True,
        )

    def test_allauth_login_page_renders(self):
        response = self.client.get(reverse("account_login"))
        self.assertEqual(response.status_code, 200)

    def test_homepage_category_card_shows_title_and_shop_action(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.category.title)
        self.assertContains(response, 'class="store-category-card__title"')
        self.assertContains(response, 'class="store-category-card__button">Shop')
        self.assertContains(response, self.category.get_absolute_url())

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_dashboard_shows_add_to_cart_products_and_ai_assistant(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ask AI to find products")
        self.assertContains(response, "Add to cart")
        self.assertContains(response, self.office_shirt.title)

    def test_add_to_cart_creates_an_active_order_line(self):
        self.client.force_login(self.user)
        response = self.client.post(self.office_shirt.get_add_to_cart_url())
        self.assertEqual(response.status_code, 302)
        order = Order.objects.get(user=self.user, ordered=False)
        line = OrderItem.objects.get(user=self.user, item=self.office_shirt, ordered=False)
        self.assertTrue(order.items.filter(pk=line.pk).exists())
        self.assertEqual(line.quantity, 1)

    def test_product_detail_renders_working_quantity_form_and_related_items(self):
        self.client.force_login(self.user)
        response = self.client.get(self.office_shirt.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="quantity"')
        self.assertContains(response, self.casual_shirt.title)

    def test_shop_and_category_pages_render_active_catalogue_items(self):
        self.client.force_login(self.user)
        shop_response = self.client.get(reverse("core:shop"))
        category_response = self.client.get(self.category.get_absolute_url())
        self.assertEqual(shop_response.status_code, 200)
        self.assertEqual(category_response.status_code, 200)
        self.assertContains(shop_response, self.office_shirt.title)
        self.assertContains(category_response, self.casual_shirt.title)

    def test_add_to_cart_respects_requested_quantity(self):
        self.client.force_login(self.user)
        self.client.post(self.office_shirt.get_add_to_cart_url(), {"quantity": "3"})
        line = OrderItem.objects.get(user=self.user, item=self.office_shirt, ordered=False)
        self.assertEqual(line.quantity, 3)

    def test_checkout_and_payment_pages_render_with_a_cart(self):
        self.client.force_login(self.user)
        order = Order.objects.create(user=self.user, ordered_date=timezone.now())
        line = OrderItem.objects.create(user=self.user, item=self.office_shirt, ordered=False)
        order.items.add(line)
        checkout_response = self.client.get(reverse("core:checkout"))
        self.assertEqual(checkout_response.status_code, 200)

        address = BillingAddress.objects.create(
            user=self.user, street_address="1 Test Street", apartment_address="",
            country="US", zip="12345", address_type="B",
        )
        order.billing_address = address
        order.save(update_fields=["billing_address"])
        payment_response = self.client.get(reverse("core:payment", kwargs={"payment_option": "stripe"}))
        self.assertEqual(payment_response.status_code, 200)
        self.assertContains(payment_response, "Stripe is not configured")

    def test_empty_cart_page_renders_without_an_active_order(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("core:order-summary"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your cart is empty.")

    def test_recommendation_assistant_uses_category_keywords_and_budget(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("core:recommendations"), {
            "preferences": "formal office workwear",
            "category": self.category.slug,
            "max_price": "60",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.office_shirt.title)
        self.assertContains(response, "fits your budget")
