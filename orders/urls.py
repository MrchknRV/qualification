from django.urls import path
from django.views.generic import TemplateView

from . import views

app_name = "orders"

urlpatterns = [
    path("add/<int:item_id>/", views.AddToCartView.as_view(), name="add_to_cart"),
    path("cart/", views.CartView.as_view(), name="cart"),
    path("cart/clear/", views.ClearCartView.as_view(), name="clear_cart"),
    path("checkout/", views.CheckoutView.as_view(), name="checkout"),
    path("create-checkout-session/", views.CreateCheckoutSessionView.as_view(), name="create_checkout"),
    path("success/", TemplateView.as_view(template_name="orders/order_success.html"), name="order_success"),
]
