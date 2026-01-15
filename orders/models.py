from django.contrib.auth import get_user_model
from django.db import models

from core.models import MenuItem

User = get_user_model()


class Order(models.Model):
    DELIVERY_CHOICES = [
        ("pickup", "Самовывоз"),
        ("delivery", "Доставка"),
    ]
    PAYMENT_CHOICES = [
        ("online", "Онлайн"),
        ("on_site", "На месте"),
    ]
    STATUS_CHOICES = [
        ("new", "Новый"),
        ("paid", "Оплачен"),
        ("preparing", "Готовится"),
        ("ready", "Готов"),
        ("delivered", "Доставлен"),
        ("cancelled", "Отменён"),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField()

    delivery_type = models.CharField(max_length=10, choices=DELIVERY_CHOICES, default="pickup")
    payment_type = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default="on_site")

    address = models.CharField(max_length=300, blank=True)
    stripe_session_id = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ #{self.id} — {self.name}"

    def update_total(self):
        self.total_price = sum(item.price * item.quantity for item in self.items.all())
        self.save(update_fields=["total_price"])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", verbose_name="Заказ")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT, verbose_name="Блюдо")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Количество")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за единицу")

    class Meta:
        verbose_name = "Элемент заказа"
        verbose_name_plural = "Элементы заказа"

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name}"

    def save(self, *args, **kwargs):
        if not self.price:
            self.price = self.menu_item.price
        super().save(*args, **kwargs)
        self.order.update_total()
