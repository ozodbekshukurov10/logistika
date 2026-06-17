"""
Dashboard App - Views
Customer, Driver, Admin Dashboards
"""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.decorators import method_decorator
from django.views.generic import View
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from datetime import timedelta
from django.http import JsonResponse

from apps.shipments.models import Order, Shipment, TrackingHistory, Payment
from apps.accounts.models import Customer, Driver
from apps.content.models import ContactRequest
from apps.core.models import Notification, ActivityLog


def is_admin(user):
    return user.is_authenticated and (user.is_staff or (hasattr(user, 'profile') and user.profile.role in ('admin', 'manager')))


def is_driver(user):
    return user.is_authenticated and hasattr(user, 'profile') and user.profile.role == 'driver'


# ============================================================
# CUSTOMER DASHBOARD
# ============================================================

@method_decorator(login_required, name='dispatch')
class CustomerDashboardView(View):
    template_name = 'dashboard/customer.html'

    def get(self, request):
        user = request.user
        orders = Order.objects.filter(customer=user).select_related().order_by('-created_at')
        active_shipments = Shipment.objects.filter(
            order__customer=user
        ).exclude(status__in=['delivered', 'cancelled', 'returned']).select_related('order', 'driver__user')

        payments = Payment.objects.filter(order__customer=user).order_by('-created_at')[:10]
        notifications = Notification.objects.filter(user=user).order_by('-created_at')[:10]

        stats = {
            'total_orders': orders.count(),
            'active': active_shipments.count(),
            'delivered': Shipment.objects.filter(order__customer=user, status='delivered').count(),
            'total_spent': orders.aggregate(total=Sum('total_price'))['total'] or 0,
        }

        # Shipment status data for chart
        status_data = Shipment.objects.filter(order__customer=user).values('status').annotate(count=Count('id'))

        return render(request, self.template_name, {
            'orders': orders[:10],
            'active_shipments': active_shipments,
            'payments': payments,
            'notifications': notifications,
            'stats': stats,
            'status_data': list(status_data),
            'page_title': 'Mening kabinetim — LogiX',
        })


# ============================================================
# DRIVER DASHBOARD
# ============================================================

@method_decorator(login_required, name='dispatch')
class DriverDashboardView(View):
    template_name = 'dashboard/driver.html'

    def get(self, request):
        if not is_driver(request.user):
            from django.shortcuts import redirect
            return redirect('core:home')

        try:
            driver = request.user.driver_profile
        except Exception:
            driver = None

        assigned_shipments = Shipment.objects.filter(
            driver=driver
        ).exclude(status__in=['delivered', 'cancelled']).select_related('order') if driver else []

        completed_today = Shipment.objects.filter(
            driver=driver,
            status='delivered',
            actual_delivery_time__date=timezone.now().date()
        ).count() if driver else 0

        recent_history = TrackingHistory.objects.filter(
            updated_by=request.user
        ).order_by('-created_at')[:10]

        stats = {
            'assigned': len(assigned_shipments),
            'completed_today': completed_today,
            'total_deliveries': driver.total_deliveries if driver else 0,
            'rating': driver.rating if driver else 0,
        }

        return render(request, self.template_name, {
            'driver': driver,
            'assigned_shipments': assigned_shipments,
            'recent_history': recent_history,
            'stats': stats,
            'page_title': 'Haydovchi kabineti — LogiX',
        })


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@method_decorator(login_required, name='dispatch')
class AdminDashboardView(View):
    template_name = 'dashboard/admin.html'

    def get(self, request):
        if not is_admin(request.user):
            from django.shortcuts import redirect
            return redirect('core:home')

        now = timezone.now()
        thirty_days_ago = now - timedelta(days=30)
        seven_days_ago = now - timedelta(days=7)

        # Core stats
        total_revenue = Payment.objects.filter(status='completed').aggregate(total=Sum('amount'))['total'] or 0
        monthly_revenue = Payment.objects.filter(
            status='completed', created_at__gte=thirty_days_ago
        ).aggregate(total=Sum('amount'))['total'] or 0

        stats = {
            'total_revenue': total_revenue,
            'monthly_revenue': monthly_revenue,
            'total_orders': Order.objects.count(),
            'pending_orders': Order.objects.filter(status='pending').count(),
            'active_shipments': Shipment.objects.exclude(status__in=['delivered', 'cancelled']).count(),
            'delivered_shipments': Shipment.objects.filter(status='delivered').count(),
            'total_customers': Customer.objects.count(),
            'total_drivers': Driver.objects.count(),
            'available_drivers': Driver.objects.filter(status='available').count(),
            'new_contacts': ContactRequest.objects.filter(status='new').count(),
        }

        # Recent orders
        recent_orders = Order.objects.select_related('customer').order_by('-created_at')[:10]

        # Revenue by day (last 7 days)
        revenue_data = []
        for i in range(7):
            day = now - timedelta(days=6 - i)
            day_revenue = Payment.objects.filter(
                status='completed',
                created_at__date=day.date()
            ).aggregate(total=Sum('amount'))['total'] or 0
            revenue_data.append({'day': day.strftime('%a'), 'revenue': float(day_revenue)})

        # Shipment status breakdown
        shipment_stats = Shipment.objects.values('status').annotate(count=Count('id'))

        # Top customers
        top_customers = Customer.objects.order_by('-total_spent')[:5]

        # Top drivers
        top_drivers = Driver.objects.order_by('-total_deliveries')[:5]

        # Recent activity
        recent_activity = ActivityLog.objects.select_related('user').order_by('-created_at')[:15]

        # Contact requests
        contact_requests = ContactRequest.objects.filter(status='new').order_by('-created_at')[:5]

        return render(request, self.template_name, {
            'stats': stats,
            'recent_orders': recent_orders,
            'revenue_data': revenue_data,
            'shipment_stats': list(shipment_stats),
            'top_customers': top_customers,
            'top_drivers': top_drivers,
            'recent_activity': recent_activity,
            'contact_requests': contact_requests,
            'page_title': 'Admin kabineti — LogiX',
        })


def admin_api_stats(request):
    """AJAX endpoint for live admin stats."""
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    stats = {
        'pending_orders': Order.objects.filter(status='pending').count(),
        'active_shipments': Shipment.objects.exclude(status__in=['delivered', 'cancelled']).count(),
        'new_contacts': ContactRequest.objects.filter(status='new').count(),
    }
    return JsonResponse(stats)
