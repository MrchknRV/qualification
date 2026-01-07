from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone


class Table(models.Model):
    number = models.PositiveIntegerField(unique=True, verbose_name="Номер столика")
    seats = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name="Количество мест")
    description = models.CharField(max_length=200, blank=True, verbose_name="Описание (например, у окна)")

    class Meta:
        ordering = ["number"]
        verbose_name = "Столик"
        verbose_name_plural = "Столики"

    def __str__(self):
        return f"Столик {self.number} ({self.seats} мест)"


class Booking(models.Model):
    TIME_SLOTS = [
        ("18:00", "18:00"),
        ("18:30", "18:30"),
        ("19:00", "19:00"),
        ("19:30", "19:30"),
        ("20:00", "20:00"),
        ("20:30", "20:30"),
        ("21:00", "21:00"),
        ("21:30", "21:30"),
        ("22:00", "22:00"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь", null=True, blank=True)
    table = models.ForeignKey(Table, on_delete=models.CASCADE, verbose_name="Столик")
    date = models.DateField(verbose_name="Дата")
    time = models.CharField(max_length=5, choices=TIME_SLOTS, verbose_name="Время")
    guests = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name="Количество гостей")
    name = models.CharField(max_length=100, verbose_name="Имя")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    email = models.EmailField(verbose_name="Email")
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("table", "date", "time")
        ordering = ["-date", "-time"]
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def __str__(self):
        return f"{self.date} {self.time} — Столик {self.table.number} ({self.guests} чел.)"
