from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from .forms import RegisterForm, LoginForm
from django.views.generic import CreateView
from django.contrib import messages

from .models import User


class CustomLoginView(LoginView):
    template_name = 'auth/login.html'
    form_class = LoginForm
    redirect_authenticated_user = True

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("booking:booking")

class RegisterView(CreateView):
    model = User
    form_class = RegisterForm
    template_name = 'auth/register.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        messages.success(self.request, 'Регистрация успешна! Добро пожаловать.')
        response = super().form_valid(form)
        login(self.request, self.object)
        return response