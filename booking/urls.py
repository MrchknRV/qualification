from django.urls import path

from . import views

app_name = "booking"

urlpatterns = [
    path("", views.BookingSelectView.as_view(), name="booking"),
    path("create/", views.BookingCreateView.as_view(), name="booking_create"),
    path("success/", views.BookingSuccessView.as_view(), name="booking_success"),
    path("cabinet/", views.BookingCabinetView.as_view(), name="cabinet"),
    path("delete/<int:pk>", views.BookingDeleteView.as_view(), name="booking_delete"),
]
