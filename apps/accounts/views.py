"""
Accounts App - Views
Register, Login, Logout, Profile Management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.views.generic import View, TemplateView
from django.utils.decorators import method_decorator
from django.http import JsonResponse

from .forms import LoginForm, RegisterForm, ProfileUpdateForm, UserProfileForm, SavedAddressForm
from .models import UserProfile, SavedAddress


class LoginView(View):
    template_name = 'accounts/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('core:home')
        form = LoginForm()
        return render(request, self.template_name, {'form': form, 'page_title': 'Kirish — LogiX'})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            remember_me = form.cleaned_data.get('remember_me')
            if not remember_me:
                request.session.set_expiry(0)
            messages.success(request, f'Xush kelibsiz, {user.first_name or user.username}!')

            # Role-based redirect
            if hasattr(user, 'profile'):
                role = user.profile.role
                if role == 'driver':
                    return redirect('dashboard:driver')
                elif role in ('admin', 'manager') or user.is_staff:
                    return redirect('dashboard:admin')

            next_url = request.GET.get('next', 'dashboard:customer')
            return redirect(next_url)
        return render(request, self.template_name, {'form': form, 'page_title': 'Kirish — LogiX'})


class RegisterView(View):
    template_name = 'accounts/register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('core:home')
        form = RegisterForm()
        return render(request, self.template_name, {'form': form, 'page_title': "Ro'yxatdan o'tish — LogiX"})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Akkauntingiz muvaffaqiyatli yaratildi!")
            return redirect('dashboard:customer')
        return render(request, self.template_name, {'form': form, 'page_title': "Ro'yxatdan o'tish — LogiX"})


class LogoutView(View):
    def post(self, request):
        logout(request)
        messages.info(request, 'Tizimdan chiqdingiz.')
        return redirect('core:home')

    def get(self, request):
        logout(request)
        return redirect('core:home')


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    template_name = 'accounts/profile.html'

    def get(self, request):
        profile_form = ProfileUpdateForm(instance=request.user)
        extended_form = UserProfileForm(instance=request.user.profile)
        return render(request, self.template_name, {
            'profile_form': profile_form,
            'extended_form': extended_form,
            'page_title': 'Mening profilim — LogiX',
        })

    def post(self, request):
        profile_form = ProfileUpdateForm(request.POST, instance=request.user)
        extended_form = UserProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if profile_form.is_valid() and extended_form.is_valid():
            profile_form.save()
            extended_form.save()
            messages.success(request, 'Profil yangilandi!')
            return redirect('accounts:profile')
        return render(request, self.template_name, {
            'profile_form': profile_form,
            'extended_form': extended_form,
            'page_title': 'Mening profilim — LogiX',
        })


@method_decorator(login_required, name='dispatch')
class ChangePasswordView(View):
    template_name = 'accounts/change_password.html'

    def get(self, request):
        form = PasswordChangeForm(request.user)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Parol muvaffaqiyatli yangilandi!')
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form})
