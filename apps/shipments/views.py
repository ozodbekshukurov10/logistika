"""
Shipments App - Views
Tracking, Calculator, Create Shipment
"""
import json
import decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import View, TemplateView
from django.contrib import messages
from django.http import JsonResponse

from .models import Order, Shipment, TrackingHistory, Vehicle, Warehouse, CargoListing
from .forms import CreateOrderForm, TrackingSearchForm, PriceCalculatorForm, CargoListingForm


class TrackingView(View):
    template_name = 'tracking/index.html'

    def get(self, request):
        form = TrackingSearchForm(request.GET or None)
        shipment = None
        tracking_history = []

        if form.is_valid():
            tracking_number = form.cleaned_data['tracking_number'].strip().upper()
            try:
                shipment = Shipment.objects.select_related('order', 'driver__user', 'vehicle').get(
                    tracking_number=tracking_number
                )
                tracking_history = shipment.tracking_history.all().order_by('-created_at')
            except Shipment.DoesNotExist:
                messages.error(request, f'Trek raqami bilan yuk topilmadi: {tracking_number}')

        return render(request, self.template_name, {
            'form': form,
            'shipment': shipment,
            'tracking_history': tracking_history,
            'page_title': 'Yukni kuzatish — LogiX',
            'meta_description': 'LogiX yukingizni real vaqt rejimida kuzating.',
        })


class PriceCalculatorView(View):
    template_name = 'calculator/index.html'

    # Base rates per kg by service type
    BASE_RATES = {
        'road': 0.85,
        'air': 4.50,
        'sea': 0.45,
        'rail': 1.20,
        'express': 6.50,
    }

    SPEED_MULTIPLIERS = {
        'standard': 1.0,
        'express': 1.5,
        'overnight': 2.2,
        'same_day': 3.5,
    }

    def get(self, request):
        form = PriceCalculatorForm()
        return render(request, self.template_name, {
            'form': form,
                'page_title': 'Narxlar kalkulyatori — LogiX',
        })

    def post(self, request):
        form = PriceCalculatorForm(request.POST)
        result = None

        if form.is_valid():
            data = form.cleaned_data
            weight = float(data['weight_kg'])
            service = data['service_type']
            speed = data['delivery_speed']

            # Volumetric weight calculation
            vol_weight = 0
            if data.get('length_cm') and data.get('width_cm') and data.get('height_cm'):
                l = float(data['length_cm'])
                w = float(data['width_cm'])
                h = float(data['height_cm'])
                vol_weight = (l * w * h) / 5000  # Standard volumetric divisor

            chargeable_weight = max(weight, vol_weight)
            base_rate = self.BASE_RATES.get(service, 1.0)
            speed_mult = self.SPEED_MULTIPLIERS.get(speed, 1.0)

            base_cost = chargeable_weight * base_rate * speed_mult

            # Surcharges
            surcharges = 0
            if data.get('is_fragile'):
                surcharges += base_cost * 0.10
            if data.get('is_hazardous'):
                surcharges += base_cost * 0.25

            fuel_surcharge = base_cost * 0.08
            subtotal = base_cost + surcharges + fuel_surcharge
            tax = subtotal * 0.05
            total = subtotal + tax

            result = {
                'chargeable_weight': round(chargeable_weight, 2),
                'base_cost': round(base_cost, 2),
                'surcharges': round(surcharges, 2),
                'fuel_surcharge': round(fuel_surcharge, 2),
                'subtotal': round(subtotal, 2),
                'tax': round(tax, 2),
                'total': round(total, 2),
                'origin': data['origin_city'],
                'destination': data['destination_city'],
                'service': dict(form.fields['service_type'].choices)[service],
                'speed': dict(form.fields['delivery_speed'].choices)[speed],
            }

        return render(request, self.template_name, {
            'form': form,
            'result': result,
            'page_title': 'Narxlar kalkulyatori — LogiX',
        })


@method_decorator(login_required, name='dispatch')
class CreateShipmentView(View):
    template_name = 'shipments/create.html'

    def get(self, request):
        form = CreateOrderForm()
        return render(request, self.template_name, {
            'form': form,
            'page_title': 'Yuk buyurtma — LogiX',
        })

    def post(self, request):
        form = CreateOrderForm(request.POST, request.FILES)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user
            # Calculate pricing
            weight = float(order.weight_kg)
            service_rates = {
                'road': 0.85, 'air': 4.50, 'sea': 0.45,
                'rail': 1.20, 'express': 6.50, 'warehousing': 25, 'customs': 150,
            }
            base = weight * service_rates.get(order.service_type, 1.0)
            order.base_price = round(base, 2)
            order.tax_amount = round(base * 0.05, 2)
            order.total_price = round(base + order.tax_amount, 2)
            order.save()

            # Auto-create shipment
            shipment = Shipment.objects.create(order=order)
            TrackingHistory.objects.create(
                shipment=shipment,
                status='created',
                location=f"{order.pickup_city}, {order.pickup_country}",
                description='Yuk buyurtmangiz qabul qilindi va qayta ishlanmoqda.',
                updated_by=request.user,
            )

            # Update customer stats
            if hasattr(request.user, 'customer_profile'):
                customer = request.user.customer_profile
                customer.total_shipments += 1
                customer.total_spent += order.total_price
                customer.update_loyalty_tier()
                customer.save()

            messages.success(request, f'Yuk yaratildi! Trek raqam: {shipment.tracking_number}')
            return redirect('shipments:tracking')

        return render(request, self.template_name, {
            'form': form,
            'page_title': 'Yuk buyurtma — LogiX',
        })


# ============================================================
# CARGO LISTING VIEWS
# ============================================================

@method_decorator(login_required, name='dispatch')
class CargoCreateView(View):
    """Create a new cargo listing."""
    template_name = 'shipments/cargo_create.html'

    def get(self, request):
        form = CargoListingForm()
        return render(request, self.template_name, {
            'form': form,
            'page_title': 'Yuk joylashtirish — LogiX',
        })

    def post(self, request):
        form = CargoListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.user = request.user
            listing.save()
            messages.success(request, 'Yuk muvaffaqiyatli joylashtirildi!')
            return redirect('shipments:my_cargo')
        return render(request, self.template_name, {
            'form': form,
            'page_title': 'Yuk joylashtirish — LogiX',
        })


class CargoListView(View):
    """List all active cargo listings."""
    template_name = 'shipments/cargo_list.html'

    def get(self, request):
        listings = CargoListing.objects.filter(status='active').order_by('-created_at')
        return render(request, self.template_name, {
            'listings': listings,
            'page_title': 'Yuklar ro\'yxati — LogiX',
        })


class CargoDetailView(View):
    """View a single cargo listing."""
    template_name = 'shipments/cargo_detail.html'

    def get(self, request, pk):
        listing = get_object_or_404(CargoListing, pk=pk)
        listing.views_count += 1
        listing.save(update_fields=['views_count'])
        return render(request, self.template_name, {
            'listing': listing,
            'page_title': f'{listing.title} — LogiX',
        })


@method_decorator(login_required, name='dispatch')
class MyCargoListView(View):
    """List current user's cargo listings."""
    template_name = 'shipments/my_cargo.html'

    def get(self, request):
        listings = CargoListing.objects.filter(user=request.user).order_by('-created_at')
        return render(request, self.template_name, {
            'listings': listings,
            'page_title': 'Mening yuklarim — LogiX',
        })


@method_decorator(login_required, name='dispatch')
class CargoUpdateView(View):
    """Edit user's cargo listing."""
    template_name = 'shipments/cargo_edit.html'

    def get(self, request, pk):
        listing = get_object_or_404(CargoListing, pk=pk, user=request.user)
        form = CargoListingForm(instance=listing)
        return render(request, self.template_name, {
            'form': form,
            'listing': listing,
            'page_title': 'Yukni tahrirlash — LogiX',
        })

    def post(self, request, pk):
        listing = get_object_or_404(CargoListing, pk=pk, user=request.user)
        form = CargoListingForm(request.POST, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, 'Yuk muvaffaqiyatli yangilandi!')
            return redirect('shipments:my_cargo')
        return render(request, self.template_name, {
            'form': form,
            'listing': listing,
            'page_title': 'Yukni tahrirlash — LogiX',
        })


@login_required
def cargo_delete(request, pk):
    """Delete a cargo listing."""
    listing = get_object_or_404(CargoListing, pk=pk, user=request.user)
    listing.delete()
    messages.success(request, 'Yuk o\'chirildi.')
    return redirect('shipments:my_cargo')


def calculate_price_ajax(request):
    """AJAX endpoint for live price calculation."""
    if request.method == 'POST':
        form = PriceCalculatorForm(request.POST)
        if form.is_valid():
            # Use same logic as PriceCalculatorView.post
            data = form.cleaned_data
            weight = float(data['weight_kg'])
            service = data['service_type']
            rates = {'road': 0.85, 'air': 4.50, 'sea': 0.45, 'rail': 1.20, 'express': 6.50}
            speed_mult = {'standard': 1.0, 'express': 1.5, 'overnight': 2.2, 'same_day': 3.5}
            base = weight * rates.get(service, 1.0) * speed_mult.get(data['delivery_speed'], 1.0)
            total = round(base * 1.13, 2)
            return JsonResponse({'success': True, 'total': total, 'base': round(base, 2)})
    return JsonResponse({'success': False})
