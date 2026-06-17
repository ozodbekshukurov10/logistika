"""
Shipments App - Models
Vehicle, Warehouse, Order, Shipment, TrackingHistory, Payment
"""
import uuid
from django.db import models
from django.contrib.auth.models import User
from apps.core.models import TimeStampedModel


def shipment_document_path(instance, filename):
    return f'shipments/{instance.tracking_number}/{filename}'


# ============================================================
# FLEET MODELS
# ============================================================

class Vehicle(TimeStampedModel):
    """Fleet vehicle registry."""

    VEHICLE_TYPES = [
        ('truck_light', 'Light Truck (< 3.5t)'),
        ('truck_medium', 'Medium Truck (3.5t - 10t)'),
        ('truck_heavy', 'Heavy Truck (> 10t)'),
        ('van', 'Van'),
        ('trailer', 'Trailer'),
        ('container', 'Container Truck'),
        ('refrigerated', 'Refrigerated Truck'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('maintenance', 'Under Maintenance'),
        ('inactive', 'Inactive'),
        ('retired', 'Retired'),
    ]

    registration = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=30, choices=VEHICLE_TYPES)
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.PositiveIntegerField()
    capacity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    capacity_m3 = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    current_driver = models.ForeignKey(
        'accounts.Driver', on_delete=models.SET_NULL, null=True, blank=True, related_name='vehicles'
    )
    last_service_date = models.DateField(null=True, blank=True)
    next_service_date = models.DateField(null=True, blank=True)
    mileage = models.PositiveIntegerField(default=0)
    fuel_type = models.CharField(max_length=20, default='Diesel')
    gps_tracker_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Vehicle'
        verbose_name_plural = 'Vehicles'

    def __str__(self):
        return f"{self.registration} — {self.make} {self.model}"


class Warehouse(TimeStampedModel):
    """Warehouse / hub locations."""

    TYPE_CHOICES = [
        ('main', 'Main Warehouse'),
        ('hub', 'Distribution Hub'),
        ('transit', 'Transit Point'),
        ('cold_storage', 'Cold Storage'),
    ]

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=10, unique=True)
    warehouse_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='hub')
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    capacity_m3 = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    current_occupancy_m3 = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_warehouses')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Warehouse'
        verbose_name_plural = 'Warehouses'

    def __str__(self):
        return f"{self.code} — {self.name}, {self.city}"

    @property
    def occupancy_percentage(self):
        if self.capacity_m3 > 0:
            return round((self.current_occupancy_m3 / self.capacity_m3) * 100, 1)
        return 0


# ============================================================
# ORDER & SHIPMENT MODELS
# ============================================================

class Order(TimeStampedModel):
    """Customer order request."""

    SERVICE_TYPES = [
        ('road', 'Road Freight'),
        ('air', 'Air Freight'),
        ('sea', 'Sea Freight'),
        ('rail', 'Rail Freight'),
        ('express', 'Express Delivery'),
        ('warehousing', 'Warehousing'),
        ('customs', 'Customs Clearance'),
    ]

    PRIORITY_CHOICES = [
        ('standard', 'Standard'),
        ('express', 'Express'),
        ('overnight', 'Overnight'),
        ('same_day', 'Same Day'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    order_number = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders')
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='standard')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Pickup
    pickup_name = models.CharField(max_length=200)
    pickup_phone = models.CharField(max_length=20)
    pickup_address = models.CharField(max_length=255)
    pickup_city = models.CharField(max_length=100)
    pickup_country = models.CharField(max_length=100)
    pickup_postal = models.CharField(max_length=20, blank=True)
    pickup_date = models.DateField()
    pickup_time_window = models.CharField(max_length=50, blank=True)

    # Delivery
    delivery_name = models.CharField(max_length=200)
    delivery_phone = models.CharField(max_length=20)
    delivery_address = models.CharField(max_length=255)
    delivery_city = models.CharField(max_length=100)
    delivery_country = models.CharField(max_length=100)
    delivery_postal = models.CharField(max_length=20, blank=True)
    estimated_delivery = models.DateField(null=True, blank=True)

    # Cargo
    cargo_description = models.TextField()
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2)
    length_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    width_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    height_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    pieces = models.PositiveIntegerField(default=1)
    is_fragile = models.BooleanField(default=False)
    is_hazardous = models.BooleanField(default=False)
    requires_refrigeration = models.BooleanField(default=False)
    declared_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    # Pricing
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Documents
    document = models.FileField(upload_to='orders/documents/', null=True, blank=True)
    special_instructions = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_order_number():
        import random, string
        prefix = 'ORD'
        suffix = ''.join(random.choices(string.digits, k=8))
        return f"{prefix}{suffix}"

    @property
    def volume_m3(self):
        if self.length_cm and self.width_cm and self.height_cm:
            return round((self.length_cm * self.width_cm * self.height_cm) / 1_000_000, 4)
        return 0


class Shipment(TimeStampedModel):
    """Active shipment assigned to a driver and vehicle."""

    STATUS_CHOICES = [
        ('created', 'Created'),
        ('pickup_scheduled', 'Pickup Scheduled'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('at_warehouse', 'At Warehouse'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('failed_delivery', 'Failed Delivery'),
        ('returned', 'Returned'),
        ('cancelled', 'Cancelled'),
    ]

    tracking_number = models.CharField(max_length=20, unique=True, editable=False)
    order = models.OneToOneField(Order, on_delete=models.PROTECT, related_name='shipment')
    driver = models.ForeignKey(
        'accounts.Driver', on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments'
    )
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True, related_name='shipments')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='created')
    current_location = models.CharField(max_length=255, blank=True)
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    actual_pickup_time = models.DateTimeField(null=True, blank=True)
    actual_delivery_time = models.DateTimeField(null=True, blank=True)
    delivery_signature = models.CharField(max_length=200, blank=True)
    delivery_photo = models.FileField(upload_to='deliveries/', null=True, blank=True)
    failure_reason = models.TextField(blank=True)
    is_insured = models.BooleanField(default=False)
    insurance_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = 'Shipment'
        verbose_name_plural = 'Shipments'
        ordering = ['-created_at']

    def __str__(self):
        return f"Shipment {self.tracking_number}"

    def save(self, *args, **kwargs):
        if not self.tracking_number:
            self.tracking_number = self.generate_tracking_number()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_tracking_number():
        import random, string
        prefix = 'LGX'
        suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=9))
        return f"{prefix}{suffix}"

    def get_status_percentage(self):
        status_map = {
            'created': 5, 'pickup_scheduled': 15, 'picked_up': 30,
            'in_transit': 50, 'at_warehouse': 60, 'out_for_delivery': 80,
            'delivered': 100, 'failed_delivery': 80, 'returned': 40, 'cancelled': 0,
        }
        return status_map.get(self.status, 0)


class TrackingHistory(TimeStampedModel):
    """Timestamped tracking events for a shipment."""

    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='tracking_history')
    status = models.CharField(max_length=30, choices=Shipment.STATUS_CHOICES)
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    description = models.TextField()
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = 'Tracking History'
        verbose_name_plural = 'Tracking Histories'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.shipment.tracking_number} — {self.status} at {self.location}"


# ============================================================
# CARGO LISTING — User-published shipment listings
# ============================================================

class CargoListing(TimeStampedModel):
    """User-published cargo listing for public visibility."""

    CARGO_TYPES = [
        ('general', 'General'),
        ('perishable', 'Perishable'),
        ('fragile', 'Fragile'),
        ('hazardous', 'Hazardous'),
        ('oversized', 'Oversized'),
        ('livestock', 'Livestock'),
        ('vehicles', 'Vehicles'),
        ('machinery', 'Machinery'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cargo_listings')
    title = models.CharField(max_length=200)
    description = models.TextField()
    cargo_type = models.CharField(max_length=20, choices=CARGO_TYPES, default='general')
    weight_kg = models.DecimalField(max_digits=10, decimal_places=2)
    length_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    width_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    height_cm = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    origin_city = models.CharField(max_length=100)
    origin_country = models.CharField(max_length=100)
    destination_city = models.CharField(max_length=100)
    destination_country = models.CharField(max_length=100)
    pickup_date = models.DateField(null=True, blank=True)
    delivery_date = models.DateField(null=True, blank=True)
    budget_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    budget_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=5, default='USD')
    is_fragile = models.BooleanField(default=False)
    requires_refrigeration = models.BooleanField(default=False)
    is_hazardous = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    views_count = models.PositiveIntegerField(default=0)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Cargo Listing'
        verbose_name_plural = 'Cargo Listings'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.origin_city} → {self.destination_city}"


class Payment(TimeStampedModel):
    """Payment records linked to orders."""

    METHOD_CHOICES = [
        ('card', 'Credit/Debit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('invoice', 'Invoice'),
        ('crypto', 'Cryptocurrency'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    payment_id = models.CharField(max_length=50, unique=True, editable=False)
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=5, default='USD')
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=100, blank=True)
    gateway_response = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.payment_id} — {self.amount} {self.currency}"

    def save(self, *args, **kwargs):
        if not self.payment_id:
            self.payment_id = f"PAY{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)
