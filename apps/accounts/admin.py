"""
Accounts App - Admin
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, Customer, Driver, SavedAddress


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'


class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_active', 'date_joined')

    def get_role(self, obj):
        return obj.profile.role if hasattr(obj, 'profile') else '—'
    get_role.short_description = 'Role'


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'company_name', 'loyalty_tier', 'total_shipments', 'total_spent', 'is_corporate')
    list_filter = ('loyalty_tier', 'is_corporate')
    search_fields = ('user__username', 'user__email', 'company_name', 'tax_id')
    readonly_fields = ('total_shipments', 'total_spent')


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('user', 'employee_id', 'license_number', 'license_type', 'status', 'total_deliveries', 'rating')
    list_filter = ('status', 'license_type')
    search_fields = ('user__username', 'employee_id', 'license_number')


@admin.register(SavedAddress)
class SavedAddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'label', 'city', 'country', 'is_default')
    list_filter = ('country', 'is_default')
    search_fields = ('user__username', 'label', 'city', 'country')
