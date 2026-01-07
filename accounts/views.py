from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy
from .forms import LoginForm, RegisterForm
from django.views.generic import CreateView

from .models import User


class CustomLoginView(LoginView):
    template_name = 'auth/login.html'
    form_class = LoginForm

    def form_valid(self, form):
        user = form.get_user()
        login(self.request, user)
        messages.success(self.request, f'Добро пожаловать обратно!')
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, 'Неверный email или пароль. Попробуйте снова.')
        return super().form_invalid(form)


class RegisterView(CreateView):
    model = User
    form_class = RegisterForm
    template_name = 'auth/register.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Регистрация успешна! Добро пожаловать.')
        return redirect(self.success_url)


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("booking:booking")
