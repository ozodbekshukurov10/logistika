"""
Core App - Views
Handles the home page view.
"""
from django.views.generic import TemplateView
from django.shortcuts import render

from apps.content.models import Testimonial, Partner, News
from apps.shipments.models import Shipment


class HomeView(TemplateView):
    template_name = 'home/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['testimonials'] = Testimonial.objects.filter(is_active=True)[:6]
        context['partners'] = Partner.objects.filter(is_active=True)[:12]
        context['latest_news'] = News.objects.filter(is_published=True).order_by('-published_at')[:3]
        context['stats'] = {
            'shipments': Shipment.objects.count() or 12450,
            'countries': 85,
            'clients': 3200,
            'years': 15,
        }
        context['page_title'] = 'LogiX — Logistikaning Kelajagi'
        context['meta_description'] = 'LogiX - avtomobil, havo, dengiz va temir yo\'l yuk tashish xizmatlarini taklif qiluvchi premium logistika platformasi.'
        return context


class RobotsView(TemplateView):
    template_name = 'seo/robots.txt'
    content_type = 'text/plain'


class SitemapView(TemplateView):
    template_name = 'seo/sitemap.xml'
    content_type = 'application/xml'

