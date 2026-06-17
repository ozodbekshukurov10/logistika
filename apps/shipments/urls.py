"""
Shipments App - URLs
"""
from django.urls import path
from . import views

app_name = 'shipments'

urlpatterns = [
    path('track/', views.TrackingView.as_view(), name='tracking'),
    path('calculator/', views.PriceCalculatorView.as_view(), name='calculator'),
    path('create/', views.CreateShipmentView.as_view(), name='create'),
    path('api/calculate/', views.calculate_price_ajax, name='calculate_ajax'),
    # Cargo Listing URLs
    path('cargo/create/', views.CargoCreateView.as_view(), name='cargo_create'),
    path('cargo/', views.CargoListView.as_view(), name='cargo_list'),
    path('cargo/<int:pk>/', views.CargoDetailView.as_view(), name='cargo_detail'),
    path('cargo/<int:pk>/edit/', views.CargoUpdateView.as_view(), name='cargo_edit'),
    path('cargo/<int:pk>/delete/', views.cargo_delete, name='cargo_delete'),
    path('my-cargo/', views.MyCargoListView.as_view(), name='my_cargo'),
]
