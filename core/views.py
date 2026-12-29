import random
import re
import string

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.generic import DetailView, ListView, View

from .forms import CheckoutForm, CouponForm, RefundForm
from .models import (
    BillingAddress,
    Category,
    Coupon,
    Item,
    Order,
    OrderItem,
    Payment,
    Refund,
)

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_ref_code():
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=20))


class PaymentView(LoginRequiredMixin, View):
    def get(self, *args, **kwargs):
        try:
            order = Order.objects.get(user=self.request.user, ordered=False)
        except Order.MultipleObjectsReturned:
            order = Order.objects.filter(user=self.request.user, ordered=False).first()
        if order.billing_address:
            context = {
                'order': order,
                'DISPLAY_COUPON_FORM': False,
                'STRIPE_PUBLIC_KEY': settings.STRIPE_PUBLIC_KEY,
                'STRIPE_CONFIGURED': bool(settings.STRIPE_PUBLIC_KEY and settings.STRIPE_SECRET_KEY),
            }
            return render(self.request, "payment.html", context)
        else:
            messages.warning(
                self.request, "u have not added a billing address")
            return redirect("core:checkout")

    def post(self, *args, **kwargs):
        try:
            order = Order.objects.get(user=self.request.user, ordered=False)
        except Order.MultipleObjectsReturned:
            order = Order.objects.filter(user=self.request.user, ordered=False).first()
        token = self.request.POST.get('stripeToken')
        amount = int(order.get_total() * 100)
        try:
            charge = stripe.Charge.create(
                amount=amount,  # cents
                currency="usd",
                source=token
            )
            # create the payment
            payment = Payment()
            payment.stripe_charge_id = charge['id']
            payment.user = self.request.user
            payment.amount = order.get_total()
            payment.save()

            # assign the payment to the order
            order.ordered = True
            order.payment = payment
            # TODO : assign ref code
            order.ref_code = create_ref_code()
            order.save()

            messages.success(self.request, "Order was successful")
            return redirect("/")

        except stripe.error.CardError as e:
            # Since it's a decline, stripe.error.CardError will be caught
            body = e.json_body
            err = body.get('error', {})
            messages.error(self.request, f"{err.get('message')}")
            return redirect("/")

        except stripe.error.RateLimitError as e:
            # Too many requests made to the API too quickly
            messages.error(self.request, "RateLimitError")
            return redirect("/")

        except stripe.error.InvalidRequestError as e:
            # Invalid parameters were supplied to Stripe's API
            messages.error(self.request, "Invalid parameters")
            return redirect("/")

        except stripe.error.AuthenticationError as e:
            # Authentication with Stripe's API failed
            # (maybe you changed API keys recently)
            messages.error(self.request, "Not Authentication")
            return redirect("/")

        except stripe.error.APIConnectionError as e:
            # Network communication with Stripe failed
            messages.error(self.request, "Network Error")
            return redirect("/")

        except stripe.error.StripeError as e:
            # Display a very generic error to the user, and maybe send
            # yourself an email
            messages.error(self.request, "Something went wrong")
            return redirect("/")

        except Exception as e:
            # send an email to ourselves
            messages.error(self.request, "Serious Error occured")
            return redirect("/")


class HomeView(ListView):
    template_name = "index.html"
    queryset = Item.objects.filter(is_active=True).select_related("category")
    context_object_name = "items"


@login_required
def dashboard(request):
    """Personalised landing page shown after a successful sign-in."""
    active_order = (
        Order.objects.filter(user=request.user, ordered=False)
        .prefetch_related("items__item")
        .first()
    )
    categories = Category.objects.filter(is_active=True).order_by("title")
    featured_items = (
        Item.objects.filter(is_active=True)
        .select_related("category")
        .order_by("-id")[:8]
    )
    display_name = (request.user.first_name or "").strip()
    if not display_name:
        display_name = request.user.get_username().split("@")[0].replace("_", " ").title()

    return render(request, "dashboard.html", {
        "display_name": display_name,
        "active_order": active_order,
        "categories": categories,
        "featured_items": featured_items,
    })


@login_required
@require_http_methods(["GET", "POST"])
def recommendation_assistant(request):
    """Rank active catalogue products against preferences supplied by the shopper.

    This is a lightweight, explainable content-based recommender. It uses the
    store's own product titles, descriptions, categories and prices; no external
    API, paid service or personal-data export is required.
    """
    categories = Category.objects.filter(is_active=True).order_by("title")
    preferences = ""
    selected_category = ""
    max_price = ""
    recommendations = None

    if request.method == "POST":
        preferences = request.POST.get("preferences", "").strip()[:300]
        selected_category = request.POST.get("category", "").strip()
        max_price = request.POST.get("max_price", "").strip()

        try:
            budget = float(max_price) if max_price else None
            if budget is not None and budget < 0:
                budget = None
        except (TypeError, ValueError):
            budget = None
            max_price = ""

        stop_words = {"and", "the", "for", "with", "some", "any", "that", "this", "from", "into", "need", "want", "something"}
        raw_terms = set(re.findall(r"[a-z0-9]{3,}", preferences.lower())) - stop_words
        synonym_map = {
            "office": {"formal", "workwear", "tailored", "smart"},
            "work": {"formal", "workwear", "office", "tailored"},
            "party": {"evening", "occasion", "dressy", "statement"},
            "casual": {"everyday", "relaxed", "comfort", "weekend"},
            "summer": {"lightweight", "linen", "breathable", "vacation"},
            "sport": {"active", "performance", "athletic", "training"},
            "travel": {"weekend", "utility", "lightweight", "versatile"},
            "minimal": {"minimal", "classic", "clean", "simple"},
        }
        expanded_terms = set(raw_terms)
        for term in raw_terms:
            expanded_terms.update(synonym_map.get(term, set()))

        selected_category_obj = categories.filter(slug=selected_category).first() if selected_category else None
        ranked = []
        products = Item.objects.filter(is_active=True).select_related("category")
        for product in products:
            searchable_text = " ".join([
                product.title or "",
                product.description_short or "",
                product.description_long or "",
                product.category.title or "",
            ]).lower()
            matched_terms = sorted(term for term in expanded_terms if term in searchable_text)
            score = len(matched_terms) * 2
            reasons = []

            if selected_category_obj and product.category_id == selected_category_obj.id:
                score += 8
                reasons.append("matches your selected category")
            if budget is not None:
                effective_price = product.discount_price if product.discount_price is not None else product.price
                if effective_price <= budget:
                    score += 4
                    reasons.append("fits your budget")
                else:
                    score -= 2
            if matched_terms:
                reasons.append("matches " + ", ".join(matched_terms[:3]))
            if not reasons:
                reasons.append("popular option from our current catalogue")

            ranked.append({"item": product, "score": score, "reason": " · ".join(reasons)})

        ranked.sort(key=lambda result: (-result["score"], result["item"].price, result["item"].title))
        recommendations = ranked[:8]

    return render(request, "recommendations.html", {
        "categories": categories,
        "preferences": preferences,
        "selected_category": selected_category,
        "max_price": max_price,
        "recommendations": recommendations,
    })


class OrderSummaryView(LoginRequiredMixin, View):
    def get(self, *args, **kwargs):
        order = (Order.objects.filter(user=self.request.user, ordered=False)
                 .prefetch_related("items__item").first())
        return render(self.request, "order_summary.html", {"object": order})


class ShopView(ListView):
    model = Item
    paginate_by = 12
    template_name = "shop.html"
    context_object_name = "items"

    def get_queryset(self):
        return Item.objects.filter(is_active=True).select_related("category").order_by("title")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.filter(is_active=True).order_by("title")
        return context


class ItemDetailView(DetailView):
    model = Item
    queryset = Item.objects.filter(is_active=True).select_related("category")
    template_name = "product-detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_items"] = (
            Item.objects.filter(category=self.object.category, is_active=True)
            .exclude(pk=self.object.pk).select_related("category").order_by("title")[:4]
        )
        return context


# class CategoryView(DetailView):
#     model = Category
#     template_name = "category.html"

class CategoryView(View):
    def get(self, *args, **kwargs):
        category = get_object_or_404(Category, slug=self.kwargs["slug"], is_active=True)
        items = Item.objects.filter(category=category, is_active=True).select_related("category").order_by("title")
        context = {
            "category": category,
            "category_title": category.title,
            "category_description": category.description,
            "category_image": category.image,
            "items": items,
            "categories": Category.objects.filter(is_active=True).order_by("title"),
        }
        return render(self.request, "category.html", context)


class CheckoutView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        try:
            order = Order.objects.get(user=request.user, ordered=False)
            form = CheckoutForm()
            context = {
                'form': form,
                'order': order
            }
            return render(request, 'checkout.html', context)
        except ObjectDoesNotExist:
            messages.error(request, "You do not have an active order")
            return redirect("core:order-summary")

    def post(self, request, *args, **kwargs):
        form = CheckoutForm(request.POST or None)
        try:
            order = Order.objects.get(user=request.user, ordered=False)
            if form.is_valid():
                street_address = form.cleaned_data.get('street_address')
                apartment_address = form.cleaned_data.get('apartment_address')
                country = form.cleaned_data.get('country')
                zip = form.cleaned_data.get('zip')
                payment_option = form.cleaned_data.get('payment_option')
                
                billing_address = BillingAddress(
                    user=request.user,
                    street_address=street_address,
                    apartment_address=apartment_address,
                    country=country,
                    zip=zip,
                    address_type='B'
                )
                billing_address.save()
                order.billing_address = billing_address
                order.save()

                if payment_option == 'S':
                    return redirect('core:payment', payment_option='stripe')
                else:
                    messages.warning(request, "Invalid payment option selected")
                    return redirect('core:checkout')
            else:
                messages.error(request, "Invalid form submission")
                return render(request, 'checkout.html', {'form': form})
        except ObjectDoesNotExist:
            messages.error(request, "You do not have an active order")
            return redirect("core:order-summary")
        except stripe.error.StripeError as e:
            messages.error(request, "Something went wrong")
            return redirect('/')
        except Exception as e:
            messages.error(request, "Serious Error occurred")
            return redirect('/')

#hello
# def home(request):
#     context = {
#         'items': Item.objects.all()
#     }
#     return render(request, "index.html", context)
#
#
# def products(request):
#     context = {
#         'items': Item.objects.all()
#     }
#     return render(request, "product-detail.html", context)
#
#
# def shop(request):
#     context = {
#         'items': Item.objects.all()
#     }
#     return render(request, "shop.html", context)


@login_required
def add_to_cart(request, slug):
    item = get_object_or_404(Item, slug=slug, is_active=True)
    raw_quantity = request.POST.get("quantity", request.GET.get("quantity", "1"))
    try:
        quantity = max(1, min(20, int(raw_quantity)))
    except (TypeError, ValueError):
        quantity = 1

    order = Order.objects.filter(user=request.user, ordered=False).first()
    if order is None:
        order = Order.objects.create(user=request.user, ordered_date=timezone.now())

    order_item = order.items.filter(item=item).first()
    if order_item:
        order_item.quantity += quantity
        order_item.save(update_fields=["quantity"])
        messages.success(request, f"Updated {item.title} quantity in your cart.")
    else:
        order_item = OrderItem.objects.filter(
            item=item, user=request.user, ordered=False
        ).exclude(pk__in=order.items.values_list("pk", flat=True)).first()
        if order_item is None:
            order_item = OrderItem.objects.create(
                item=item, user=request.user, ordered=False, quantity=quantity
            )
        else:
            order_item.quantity = quantity
            order_item.save(update_fields=["quantity"])
        order.items.add(order_item)
        messages.success(request, f"{item.title} was added to your cart.")

    return redirect("core:order-summary")


@login_required
def remove_from_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)
    order_qs = Order.objects.filter(
        user=request.user,
        ordered=False)
    if order_qs.exists():
        order = order_qs[0]
        # check if the order item is in the order
        if order.items.filter(item__slug=item.slug).exists():
            order_item = OrderItem.objects.filter(
                item=item,
                user=request.user,
                ordered=False
            )[0]
            order.items.remove(order_item)
            messages.info(request, "Item was removed from your cart.")
            return redirect("core:order-summary")
        else:
            # add a message saying the user dosent have an order
            messages.info(request, "Item was not in your cart.")
            return redirect("core:product", slug=slug)
    else:
        # add a message saying the user dosent have an order
        messages.info(request, "u don't have an active order.")
        return redirect("core:product", slug=slug)
    return redirect("core:product", slug=slug)


@login_required
def remove_single_item_from_cart(request, slug):
    item = get_object_or_404(Item, slug=slug)
    order_qs = Order.objects.filter(
        user=request.user,
        ordered=False)
    if order_qs.exists():
        order = order_qs[0]
        # check if the order item is in the order
        if order.items.filter(item__slug=item.slug).exists():
            order_item = OrderItem.objects.filter(
                item=item,
                user=request.user,
                ordered=False
            )[0]
            if order_item.quantity > 1:
                order_item.quantity -= 1
                order_item.save()
            else:
                order.items.remove(order_item)
            messages.info(request, "This item qty was updated.")
            return redirect("core:order-summary")
        else:
            # add a message saying the user dosent have an order
            messages.info(request, "Item was not in your cart.")
            return redirect("core:product", slug=slug)
    else:
        # add a message saying the user dosent have an order
        messages.info(request, "u don't have an active order.")
        return redirect("core:product", slug=slug)
    return redirect("core:product", slug=slug)


def get_coupon(request, code):
    try:
        coupon = Coupon.objects.get(code=code)
        return coupon
    except Coupon.MultipleObjectsReturned:
        coupon = Coupon.objects.filter(code=code).first()
        return coupon
    except ObjectDoesNotExist:
        messages.info(request, "This coupon does not exist")
        return redirect("core:checkout")


class AddCouponView(LoginRequiredMixin, View):
    def post(self, *args, **kwargs):
        form = CouponForm(self.request.POST or None)
        if form.is_valid():
            try:
                code = form.cleaned_data.get('code')
                order = Order.objects.get(
                    user=self.request.user, ordered=False)
                order.coupon = get_coupon(self.request, code)
                order.save()
                messages.success(self.request, "Successfully added coupon")
                return redirect("core:checkout")

            except ObjectDoesNotExist:
                messages.info(request, "You do not have an active order")
                return redirect("core:checkout")


class RequestRefundView(LoginRequiredMixin, View):
    def get(self, *args, **kwargs):
        form = RefundForm()
        context = {
            'form': form
        }
        return render(self.request, "request_refund.html", context)

    def post(self, *args, **kwargs):
        form = RefundForm(self.request.POST)
        if form.is_valid():
            ref_code = form.cleaned_data.get('ref_code')
            message = form.cleaned_data.get('message')
            email = form.cleaned_data.get('email')
            # edit the order
            try:
                order = Order.objects.get(ref_code=ref_code)
                order.refund_requested = True
                order.save()

                # store the refund
                refund = Refund()
                refund.order = order
                refund.reason = message
                refund.email = email
                refund.save()

                messages.info(self.request, "Your request was received")
                return redirect("core:request-refund")

            except ObjectDoesNotExist:
                messages.info(self.request, "This order does not exist")
                return redirect("core:request-refund")
    def signup_view(request):
        if request.method == 'POST':
            username = request.POST['username']
            password = request.POST['password']
            # Check if the username already exists
            if User.objects.filter(username=username).exists():
            # Handle the error (e.g., return an error message to the user)
                messages.error(request, 'Username already exists')
                return render(request, 'signup.html')
            try:
                user = User.objects.create_user(username=username, password=password)
                user.save()
                # Redirect to a success page
                return redirect('success_url')
            except IntegrityError:
                # Handle the error (e.g., return an error message to the user)
                messages.error(request, 'An error occurred. Please try again.')
                return render(request, 'signup.html')
        else:
            return render(request, 'signup.html')
    
    def login_view(request):
        if request.method == 'POST':
            username = request.POST['username']
            password = request.POST['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')  # Redirect to a success page
            else:
                messages.error(request, 'Invalid username or password')
                return render(request, 'login.html')
        else:
            return render(request, 'login.html')



