"""
Shipments App - Forms
"""
from django import forms
from .models import Order, TrackingHistory, CargoListing


COUNTRY_CHOICES = [
    ('', '— Mamlakatni tanlang —'),
    ('US', 'United States'), ('GB', 'United Kingdom'), ('DE', 'Germany'),
    ('FR', 'France'), ('IT', 'Italy'), ('ES', 'Spain'), ('NL', 'Netherlands'),
    ('CH', 'Switzerland'), ('AE', 'UAE'), ('SA', 'Saudi Arabia'),
    ('CN', 'China'), ('JP', 'Japan'), ('KR', 'South Korea'),
    ('SG', 'Singapore'), ('AU', 'Australia'), ('CA', 'Canada'),
    ('BR', 'Brazil'), ('ZA', 'South Africa'), ('IN', 'India'),
    ('RU', 'Russia'), ('UZ', 'Uzbekistan'), ('KZ', 'Kazakhstan'),
]

INPUT_CLASS = 'form-control logix-input'
SELECT_CLASS = 'form-select logix-input'


class CreateOrderForm(forms.ModelForm):
    """Multi-step order creation form."""

    pickup_country = forms.ChoiceField(choices=COUNTRY_CHOICES, widget=forms.Select(attrs={'class': SELECT_CLASS}))
    delivery_country = forms.ChoiceField(choices=COUNTRY_CHOICES, widget=forms.Select(attrs={'class': SELECT_CLASS}))
    pickup_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'})
    )

    class Meta:
        model = Order
        fields = [
            'service_type', 'priority',
            'pickup_name', 'pickup_phone', 'pickup_address', 'pickup_city',
            'pickup_country', 'pickup_postal', 'pickup_date', 'pickup_time_window',
            'delivery_name', 'delivery_phone', 'delivery_address', 'delivery_city',
            'delivery_country', 'delivery_postal',
            'cargo_description', 'weight_kg', 'length_cm', 'width_cm', 'height_cm',
            'pieces', 'is_fragile', 'is_hazardous', 'requires_refrigeration',
            'declared_value', 'document', 'special_instructions',
        ]
        widgets = {
            'service_type': forms.Select(attrs={'class': SELECT_CLASS}),
            'priority': forms.Select(attrs={'class': SELECT_CLASS}),
            'pickup_name': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'To\'liq ism'}),
            'pickup_phone': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '+998 90 123 45 67'}),
            'pickup_address': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Manzil'}),
            'pickup_city': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Shahar'}),
            'pickup_postal': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Pochta indeksi'}),
            'pickup_time_window': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Masalan: 09:00 - 12:00'}),
            'delivery_name': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Qabul qiluvchi F.I.SH'}),
            'delivery_phone': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '+998 90 123 45 67'}),
            'delivery_address': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Yetkazish manzili'}),
            'delivery_city': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Shahar'}),
            'delivery_postal': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Pochta indeksi'}),
            'cargo_description': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 3, 'placeholder': 'Yuk tarkibini tavsiflang'}),
            'weight_kg': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Og\'irlik (kg)', 'step': '0.01'}),
            'length_cm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Uzunlik (sm)'}),
            'width_cm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Kenglik (sm)'}),
            'height_cm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Balandlik (sm)'}),
            'pieces': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': '1'}),
            'declared_value': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'USD', 'step': '0.01'}),
            'document': forms.FileInput(attrs={'class': INPUT_CLASS, 'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx'}),
            'special_instructions': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 3}),
            'is_fragile': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_hazardous': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'requires_refrigeration': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class TrackingSearchForm(forms.Form):
    tracking_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': INPUT_CLASS,
            'placeholder': 'Trek raqamini kiriting (masalan: LGXAB1234567)',
            'autocomplete': 'off',
        })
    )


class PriceCalculatorForm(forms.Form):
    SERVICE_CHOICES = [
        ('road', 'Avtomobil transporti'),
        ('air', 'Havo transporti'),
        ('sea', 'Dengiz transporti'),
        ('rail', 'Temir yo\'l transporti'),
        ('express', 'Ekspress yetkazish'),
    ]

    SPEED_CHOICES = [
        ('standard', 'Standart (5-7 kun)'),
        ('express', 'Ekspress (2-3 kun)'),
        ('overnight', 'Kechalab (Ertasi kuni)'),
        ('same_day', 'Shu kunning o\'zida'),
    ]

    origin_city = forms.CharField(
        widget=forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Jo\'natish shahri / Mamlakati'})
    )
    destination_city = forms.CharField(
        widget=forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Qabul qilish shahri / Mamlakati'})
    )
    service_type = forms.ChoiceField(
        choices=SERVICE_CHOICES,
        widget=forms.Select(attrs={'class': SELECT_CLASS})
    )
    weight_kg = forms.DecimalField(
        min_value=0.1, max_value=50000,
        widget=forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Og\'irlik (kg)', 'step': '0.1'})
    )
    length_cm = forms.DecimalField(
        min_value=1, required=False,
        widget=forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Uzunlik (sm)'})
    )
    width_cm = forms.DecimalField(
        min_value=1, required=False,
        widget=forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Kenglik (sm)'})
    )
    height_cm = forms.DecimalField(
        min_value=1, required=False,
        widget=forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Balandlik (sm)'})
    )
    delivery_speed = forms.ChoiceField(
        choices=SPEED_CHOICES,
        widget=forms.Select(attrs={'class': SELECT_CLASS})
    )
    is_fragile = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    is_hazardous = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))


class CargoListingForm(forms.ModelForm):
    CARGO_TYPE_CHOICES = [
        ('', '— Yuk turini tanlang —'),
    ] + CargoListing.CARGO_TYPES

    CARGO_STATUS_CHOICES = [
        ('', '— Holatni tanlang —'),
    ] + CargoListing.STATUS_CHOICES

    cargo_type = forms.ChoiceField(
        choices=CARGO_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': SELECT_CLASS})
    )
    status = forms.ChoiceField(
        required=False,
        choices=CARGO_STATUS_CHOICES,
        widget=forms.Select(attrs={'class': SELECT_CLASS})
    )

    class Meta:
        model = CargoListing
        fields = [
            'title', 'description', 'cargo_type',
            'weight_kg', 'length_cm', 'width_cm', 'height_cm',
            'origin_city', 'origin_country', 'destination_city', 'destination_country',
            'pickup_date', 'delivery_date',
            'budget_min', 'budget_max', 'currency',
            'is_fragile', 'requires_refrigeration', 'is_hazardous',
            'contact_phone', 'contact_email',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Yuk nomi (masalan: 20 tonna qurilish materiali)'}),
            'description': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 4, 'placeholder': 'Yuk haqida batafsil ma\'lumot'}),
            'weight_kg': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Og\'irlik (kg)', 'step': '0.01'}),
            'length_cm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Uzunlik (sm)'}),
            'width_cm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Kenglik (sm)'}),
            'height_cm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Balandlik (sm)'}),
            'origin_city': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Jo\'natish shahri'}),
            'origin_country': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Jo\'natish mamlakati'}),
            'destination_city': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Qabul qilish shahri'}),
            'destination_country': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Qabul qilish mamlakati'}),
            'pickup_date': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
            'delivery_date': forms.DateInput(attrs={'class': INPUT_CLASS, 'type': 'date'}),
            'budget_min': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Minimal byudjet', 'step': '0.01'}),
            'budget_max': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'Maksimal byudjet', 'step': '0.01'}),
            'currency': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': 'USD'}),
            'contact_phone': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '+998 90 123 45 67'}),
            'contact_email': forms.EmailInput(attrs={'class': INPUT_CLASS, 'placeholder': 'your@email.com'}),
            'is_fragile': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'requires_refrigeration': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_hazardous': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
