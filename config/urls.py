from django.contrib import admin
from django.urls import path, include
from django.views import generic

urlpatterns = [
    path("admin/", admin.site.urls),
    path("core/", include("core.urls", namespace='core')),
    path("booking/", include("booking.urls", namespace='booking')),

    path("", generic.TemplateView.as_view(template_name="home.html"), name="home"),
    path("about/", generic.TemplateView.as_view(template_name="about.html"), name="about"),

    path('accounts/', include('accounts.urls')),

    path("orders/", include("orders.urls", namespace='orders')),
]
