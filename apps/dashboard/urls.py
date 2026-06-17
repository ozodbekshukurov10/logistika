"""
Dashboard App - URLs
"""
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('customer/', views.CustomerDashboardView.as_view(), name='customer'),
    path('driver/', views.DriverDashboardView.as_view(), name='driver'),
    path('admin/', views.AdminDashboardView.as_view(), name='admin'),
    path('api/stats/', views.admin_api_stats, name='api_stats'),
]
