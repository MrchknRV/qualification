from django.urls import path
from . import views

app_name = 'booking'

urlpatterns = [
    path('', views.BookingSelectView.as_view(), name='booking'),
    path('create/', views.BookingCreateView.as_view(), name='booking_create'),
    path('success/', views.BookingSuccessView.as_view(), name='booking_success'),
    #
    # path('api/bookings/', views.BookingEventsAPI.as_view(), name='booking_events_api'),
]
