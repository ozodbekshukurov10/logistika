"""
Shipments App - Admin
"""
from django.contrib import admin
from .models import Vehicle, Warehouse, Order, Shipment, TrackingHistory, Payment


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('registration', 'vehicle_type', 'make', 'model', 'year', 'capacity_kg', 'status', 'current_driver')
    list_filter = ('vehicle_type', 'status', 'fuel_type')
    search_fields = ('registration', 'make', 'model', 'gps_tracker_id')


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'warehouse_type', 'city', 'country', 'occupancy_percentage', 'is_active')
    list_filter = ('warehouse_type', 'country', 'is_active')
    search_fields = ('code', 'name', 'city', 'country')


class TrackingHistoryInline(admin.TabularInline):
    model = TrackingHistory
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer', 'service_type', 'priority', 'status',
                    'pickup_city', 'delivery_city', 'total_price', 'created_at')
    list_filter = ('service_type', 'priority', 'status', 'created_at')
    search_fields = ('order_number', 'customer__username', 'customer__email',
                     'pickup_city', 'delivery_city')
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'get_customer', 'driver', 'vehicle', 'status',
                    'current_location', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('tracking_number', 'order__order_number', 'current_location')
    readonly_fields = ('tracking_number', 'created_at', 'updated_at')
    inlines = [TrackingHistoryInline]

    def get_customer(self, obj):
        return obj.order.customer.get_full_name() or obj.order.customer.username
    get_customer.short_description = 'Customer'


@admin.register(TrackingHistory)
class TrackingHistoryAdmin(admin.ModelAdmin):
    list_display = ('shipment', 'status', 'location', 'updated_by', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('shipment__tracking_number', 'location', 'description')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'get_customer', 'amount', 'currency', 'method', 'status', 'created_at')
    list_filter = ('method', 'status', 'currency', 'created_at')
    search_fields = ('payment_id', 'transaction_id', 'order__order_number')
    readonly_fields = ('payment_id', 'created_at', 'updated_at')

    def get_customer(self, obj):
        return obj.order.customer.get_full_name() or obj.order.customer.username
    get_customer.short_description = 'Customer'
