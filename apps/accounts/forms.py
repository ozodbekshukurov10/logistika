"""
Accounts App - Forms
Registration, Login, Profile Update
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from .models import UserProfile, Customer, Driver, SavedAddress


class LoginForm(AuthenticationForm):
    """Premium styled login form."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control logix-input',
            'placeholder': 'Foydalanuvchi nomi yoki Email',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control logix-input',
            'placeholder': 'Parol',
            'autocomplete': 'current-password',
        })
    )
    remember_me = forms.BooleanField(required=False, initial=False)


class RegisterForm(forms.ModelForm):
    """User registration with role selection."""

    ROLE_CHOICES = [
        ('customer', 'Mijoz'),
        ('driver', 'Haydovchi'),
    ]

    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Ism'})
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Familiya'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Email manzil'})
    )
    password1 = forms.CharField(
        label='Parol',
        widget=forms.PasswordInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Parol (kamida 8 belgi)'})
    )
    password2 = forms.CharField(
        label='Parolni tasdiqlang',
        widget=forms.PasswordInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Parolni takrorlang'})
    )
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Telefon raqam'})
    )
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control logix-input'})
    )
    agree_terms = forms.BooleanField(required=True)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Foydalanuvchi nomi'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Bu email bilan akkaunt allaqachon mavjud.')
        return email

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Parollar mos kelmadi.')
        if len(p1) < 8:
            raise forms.ValidationError('Parol kamida 8 belgidan iborat bo\'lishi kerak.')
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            profile = user.profile
            profile.phone = self.cleaned_data.get('phone', '')
            profile.role = self.cleaned_data.get('role', 'customer')
            profile.save()
            if profile.role == 'customer':
                Customer.objects.get_or_create(user=user)
        return user


class ProfileUpdateForm(forms.ModelForm):
    """Update basic user info."""
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Ism'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Familiya'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control logix-input'})
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')


class UserProfileForm(forms.ModelForm):
    """Extended profile form."""
    class Meta:
        model = UserProfile
        fields = ('phone', 'avatar', 'bio', 'address', 'city', 'country', 'postal_code')
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control logix-input'}),
            'bio': forms.Textarea(attrs={'class': 'form-control logix-input', 'rows': 3}),
            'address': forms.TextInput(attrs={'class': 'form-control logix-input'}),
            'city': forms.TextInput(attrs={'class': 'form-control logix-input'}),
            'country': forms.TextInput(attrs={'class': 'form-control logix-input'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control logix-input'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control logix-input', 'accept': 'image/*'}),
        }


class SavedAddressForm(forms.ModelForm):
    class Meta:
        model = SavedAddress
        fields = ('label', 'recipient_name', 'phone', 'address_line1', 'address_line2',
                  'city', 'state', 'postal_code', 'country', 'is_default')
        widgets = {
            f: forms.TextInput(attrs={'class': 'form-control logix-input'})
            for f in ('label', 'recipient_name', 'phone', 'address_line1',
                      'address_line2', 'city', 'state', 'postal_code', 'country')
        }
