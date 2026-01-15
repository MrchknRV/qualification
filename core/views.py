import stripe
from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, TemplateView, View

from .models import Category


class HomeView(TemplateView):
    template_name = "home.html"

    def post(self, request):
        name = request.POST.get("name")
        contact = request.POST.get("contact")
        message = request.POST.get("message")

        if name and contact and message:
            full_message = f"Обратная связь от {name} ({contact}):\n\n{message}"
            send_mail(
                "Обратная связь с сайта Senza Fretta",
                full_message,
                "no-reply@senzafretta.ru",
                ["admin@senzafretta.ru"],
                fail_silently=True,
            )
            messages.success(request, "Спасибо за ваше сообщение! Мы свяжемся с вами в ближайшее время.")
        else:
            messages.error(request, "Пожалуйста, заполните все поля.")

        return redirect("home")


class MenuView(ListView):
    template_name = "menu.html"
    context_object_name = "categories"

    def get_queryset(self):
        return (
            Category.objects.prefetch_related("items__category")
            .filter(items__is_available=True)
            .distinct()
            .order_by("order")
        )


stripe.api_key = settings.STRIPE_SECRET_KEY


class CreateCheckoutSessionView(View):
    def post(self, request):
        cart = request.session.get("cart", {})
        line_items = []
        for item_id, data in cart.items():
            line_items.append(
                {
                    "price_data": {
                        "currency": "rub",
                        "product_data": {
                            "name": data["name"],
                        },
                        "unit_amount": int(float(data["price"]) * 100),
                    },
                    "quantity": data["quantity"],
                }
            )

        session = stripe.checkout.sessions.create(
            payment_method_types=["card"],
            line_items=line_items,
            mode="payment",
            success_url=request.build_absolute_uri(reverse_lazy("home")) + "?payment=success",
            cancel_url=request.build_absolute_uri(reverse_lazy("cart")),
        )
        return redirect(session.url, code=303)
