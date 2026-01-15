from django.contrib import admin

from .models import Booking, Table


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ["number", "seats", "description"]
    search_fields = ["number"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["date", "time", "table", "name", "guests", "phone"]
    list_filter = ["date", "table", "time"]
    search_fields = ["name", "phone", "email"]
