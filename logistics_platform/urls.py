"""
LogiX Platform - Root URL Configuration
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap

# Admin customization
admin.site.site_header = 'LogiX Administration'
admin.site.site_title = 'LogiX Admin'
admin.site.index_title = 'Logistics Control Center'

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Core / Public pages
    path('', include('apps.core.urls')),

    # Authentication
    path('accounts/', include('apps.accounts.urls')),

    # Shipments
    path('shipments/', include('apps.shipments.urls')),

    # Content (News, About, Services, Contact)
    path('', include('apps.content.urls')),

    # Dashboards
    path('dashboard/', include('apps.dashboard.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
