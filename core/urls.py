from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("menu/", views.MenuView.as_view(), name="menu"),
]
