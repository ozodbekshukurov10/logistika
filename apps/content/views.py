"""
Content App - Views
About, Services, News, Contact
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import View, TemplateView, DetailView
from django.contrib import messages

from .models import News, Testimonial, Partner, TeamMember, Achievement, ContactRequest
from .forms import ContactForm


class AboutView(TemplateView):
    template_name = 'about/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['team_members'] = TeamMember.objects.filter(is_active=True)
        context['achievements'] = Achievement.objects.all()
        context['page_title'] = 'Biz haqimizda — LogiX'
        context['meta_description'] = 'LogiX haqida — tariximiz, maqsadimiz va jamoamiz.'
        return context


class ServicesView(TemplateView):
    template_name = 'services/index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Xizmatlarimiz — LogiX'
        context['meta_description'] = 'LogiX avtomobil, havo, dengiz, temir yo\'l yuk tashish va boshqa xizmatlarni taklif qiladi.'
        return context


class NewsListView(View):
    template_name = 'news/index.html'

    def get(self, request):
        category = request.GET.get('category', '')
        articles = News.objects.filter(is_published=True)
        if category:
            articles = articles.filter(category=category)
        articles = articles.order_by('-published_at')

        return render(request, self.template_name, {
            'articles': articles,
            'current_category': category,
            'categories': News.CATEGORY_CHOICES,
            'page_title': 'Yangiliklar — LogiX',
        })


class NewsDetailView(View):
    template_name = 'news/detail.html'

    def get(self, request, slug):
        article = get_object_or_404(News, slug=slug, is_published=True)
        article.views_count += 1
        article.save(update_fields=['views_count'])

        related = News.objects.filter(
            is_published=True, category=article.category
        ).exclude(id=article.id)[:3]

        return render(request, self.template_name, {
            'article': article,
            'related_articles': related,
            'page_title': f"{article.title} — LogiX",
            'meta_description': article.meta_description or article.excerpt,
        })


class ContactView(View):
    template_name = 'contact/index.html'

    def get(self, request):
        form = ContactForm()
        return render(request, self.template_name, {
            'form': form,
            'page_title': 'Aloqa — LogiX',
            'meta_description': 'LogiX bilan bog\'laning. Narx so\'rang, yordam oling.',
        })

    def post(self, request):
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            contact.ip_address = x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')
            contact.save()
            messages.success(request, 'Xabaringiz uchun rahmat. 24 soat ichida javob beramiz.')
            return redirect('content:contact')
        return render(request, self.template_name, {
            'form': form,
            'page_title': 'Aloqa — LogiX',
        })
