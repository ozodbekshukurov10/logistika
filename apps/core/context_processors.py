"""
Core App - Context Processors
Global template context injected into every template.
"""
from django.conf import settings
from .models import Notification


def global_context(request):
    """Inject global variables into all templates."""
    context = {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'LogiX'),
        'SITE_DOMAIN': getattr(settings, 'SITE_DOMAIN', 'localhost:8000'),
    }

    # Unread notification count for authenticated users
    if request.user.is_authenticated:
        context['unread_notifications_count'] = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        context['recent_notifications'] = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).order_by('-created_at')[:5]
    else:
        context['unread_notifications_count'] = 0
        context['recent_notifications'] = []

    return context
