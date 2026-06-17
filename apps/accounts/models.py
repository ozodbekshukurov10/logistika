"""
Accounts App - Models
UserProfile, Customer, Driver
"""
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.core.models import TimeStampedModel


def profile_picture_path(instance, filename):
    return f'profiles/{instance.user.id}/{filename}'


def driver_document_path(instance, filename):
    return f'drivers/{instance.user.id}/docs/{filename}'


class UserProfile(TimeStampedModel):
    """Extended user profile with role-based access."""

    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('driver', 'Driver'),
        ('admin', 'Administrator'),
        ('manager', 'Manager'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.FileField(upload_to=profile_picture_path, null=True, blank=True)
    bio = models.TextField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    is_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.role})"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def is_customer(self):
        return self.role == 'customer'

    @property
    def is_driver(self):
        return self.role == 'driver'

    @property
    def is_admin(self):
        return self.role in ('admin', 'manager') or self.user.is_staff

    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return '/static/images/default-avatar.svg'


class Customer(TimeStampedModel):
    """Customer-specific profile data."""

    LOYALTY_TIER_CHOICES = [
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
        ('platinum', 'Platinum'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    company_name = models.CharField(max_length=200, blank=True)
    company_registration = models.CharField(max_length=100, blank=True)
    tax_id = models.CharField(max_length=100, blank=True)
    loyalty_tier = models.CharField(max_length=20, choices=LOYALTY_TIER_CHOICES, default='bronze')
    total_shipments = models.PositiveIntegerField(default=0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    credit_limit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    preferred_service = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    is_corporate = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}"

    def update_loyalty_tier(self):
        """Auto-upgrade loyalty tier based on total spent."""
        if self.total_spent >= 50000:
            self.loyalty_tier = 'platinum'
        elif self.total_spent >= 20000:
            self.loyalty_tier = 'gold'
        elif self.total_spent >= 5000:
            self.loyalty_tier = 'silver'
        else:
            self.loyalty_tier = 'bronze'
        self.save(update_fields=['loyalty_tier'])


class Driver(TimeStampedModel):
    """Driver profile with vehicle assignment and status."""

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('on_duty', 'On Duty'),
        ('off_duty', 'Off Duty'),
        ('on_leave', 'On Leave'),
        ('suspended', 'Suspended'),
    ]

    LICENSE_TYPES = [
        ('A', 'Class A — Heavy Truck'),
        ('B', 'Class B — Medium Truck'),
        ('C', 'Class C — Light Vehicle'),
        ('D', 'Class D — Bus/Passenger'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='driver_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    license_number = models.CharField(max_length=50, unique=True)
    license_type = models.CharField(max_length=5, choices=LICENSE_TYPES, default='A')
    license_expiry = models.DateField()
    license_document = models.FileField(upload_to=driver_document_path, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    current_location = models.CharField(max_length=255, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    total_deliveries = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)
    hire_date = models.DateField(null=True, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Driver'
        verbose_name_plural = 'Drivers'

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.employee_id}"

    @property
    def is_available(self):
        return self.status == 'available'


class SavedAddress(TimeStampedModel):
    """Customer saved addresses for quick shipment creation."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_addresses')
    label = models.CharField(max_length=100)
    recipient_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Saved Address'
        verbose_name_plural = 'Saved Addresses'
        ordering = ['-is_default', 'label']

    def __str__(self):
        return f"{self.user.username} - {self.label} ({self.city})"


# ---- Signals ----

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
