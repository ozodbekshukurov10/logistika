"""
Content App - Forms
Contact form
"""
from django import forms
from .models import ContactRequest


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactRequest
        fields = ('name', 'email', 'phone', 'company', 'subject', 'message')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'To\'liq ismingiz'}),
            'email': forms.EmailInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Email manzil'}),
            'phone': forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Telefon raqam (ixtiyoriy)'}),
            'company': forms.TextInput(attrs={'class': 'form-control logix-input', 'placeholder': 'Kompaniya nomi (ixtiyoriy)'}),
            'subject': forms.Select(attrs={'class': 'form-select logix-input'}),
            'message': forms.Textarea(attrs={
                'class': 'form-control logix-input',
                'placeholder': 'Logistika ehtiyojlaringiz haqida yozing...',
                'rows': 6,
            }),
        }
