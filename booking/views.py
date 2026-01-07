from datetime import date

from django.contrib import messages
from django.http import JsonResponse
from django.views import View
from django.views.generic import TemplateView, CreateView, ListView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.core.mail import send_mail
from .models import Booking, Table
from .forms import BookingForm


class BookingCreateView(SuccessMessageMixin, CreateView):
    model = Booking
    form_class = BookingForm
    template_name = 'booking/booking_form.html'
    success_url = reverse_lazy('booking:booking_success')
    success_message = "Ваша бронь успешно создана! Мы ждём вас в Senza Fretta."

    # mixins = [LoginRequiredMixin]

    def get_initial(self):
        initial = super().get_initial()
        if self.request.user.is_authenticated:
            initial['name'] = self.request.user.get_full_name() or self.request.user.username
            initial['email'] = self.request.user.email

        initial.update({
            'date': self.request.GET.get('date'),
            'time': self.request.GET.get('time'),
            'table': self.request.GET.get('table'),
        })
        return initial

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.user = self.request.user

        response = super().form_valid(form)

        send_mail(
            subject='Новая бронь в Senza Fretta',
            message=f"""
            Новая бронь:
            Столик: {self.object.table}
            Дата: {self.object.date}
            Время: {self.object.time}
            Гостей: {self.object.guests}
            Имя: {self.object.name}
            Телефон: {self.object.phone}
            Email: {self.object.email}
            """,
            from_email='no-reply@senzafretta.ru',
            recipient_list=['admin@senzafretta.ru'],
            fail_silently=True,
        )

        send_mail(
            subject='Подтверждение брони в Senza Fretta',
            message=f"Уважаемый {self.object.name},\n\nВаша бронь на {self.object.date} в {self.object.time} подтверждена!\nСтолик №{self.object.table.number}\n\nДо встречи!",
            from_email='no-reply@senzafretta.ru',
            recipient_list=[self.object.email],
            fail_silently=True,
        )

        return response


class BookingSuccessView(TemplateView):
    template_name = 'booking/success.html'


class BookingSelectView(ListView):
    template_name = 'booking/booking.html'
    context_object_name = 'available_tables'

    def get_queryset(self):
        selected_date = self.request.GET.get('date')
        selected_time = self.request.GET.get('time')
        if selected_date and selected_time:
            booked_tables = Booking.objects.filter(date=selected_date, time=selected_time).values_list('table_id',
                                                                                                       flat=True)
            return Table.objects.exclude(id__in=booked_tables)
        return Table.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['selected_date'] = self.request.GET.get('date')
        context['selected_time'] = self.request.GET.get('time')
        context['time_slots'] = [choice[0] for choice in Booking.TIME_SLOTS]
        context['today'] = date.today().isoformat()
        return context


class BookingCabinetView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'booking/cabinet.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by('-date', '-time')


class BookingDeleteView(LoginRequiredMixin, DeleteView):
    model = Booking
    success_url = reverse_lazy('booking:cabinet')

    def delete(self, request, *args, **kwargs):
        booking = self.get_object()
        if booking.user != request.user:
            messages.error(request, "Вы не можете отменить чужую бронь.")
            return self.success_url
        messages.success(request, f"Бронь на {booking.date} в {booking.time} отменена.")
        response = super().delete(request, *args, **kwargs)

        send_mail(
            'Бронь отменена',
            f"Пользователь {booking.name} отменил бронь:\nСтолик {booking.table} на {booking.date} в {booking.time}",
            'no-reply@senzafretta.ru',
            ['admin@senzafretta.ru'],
            fail_silently=True,
        )
        return response
