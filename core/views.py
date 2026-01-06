from django.views.generic import ListView
from .models import Category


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
