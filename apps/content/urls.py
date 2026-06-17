"""
Content App - URLs
"""
from django.urls import path
from . import views

app_name = 'content'

urlpatterns = [
    path('about/', views.AboutView.as_view(), name='about'),
    path('services/', views.ServicesView.as_view(), name='services'),
    path('news/', views.NewsListView.as_view(), name='news'),
    path('news/<slug:slug>/', views.NewsDetailView.as_view(), name='news_detail'),
    path('contact/', views.ContactView.as_view(), name='contact'),
]
