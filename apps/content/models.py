"""
Content App - Models
News, Testimonial, Partner, Gallery, ContactRequest
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from apps.core.models import TimeStampedModel


class News(TimeStampedModel):
    """News and blog articles."""

    CATEGORY_CHOICES = [
        ('company', 'Kompaniya yangiliklari'),
        ('industry', 'Soha tahlillari'),
        ('technology', 'Texnologiya'),
        ('sustainability', 'Barqarorlik'),
        ('awards', 'Mukofotlar'),
    ]

    title = models.CharField(max_length=300)
    slug = models.SlugField(max_length=320, unique=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='company')
    excerpt = models.TextField(max_length=500)
    body = models.TextField()
    featured_image = models.FileField(upload_to='news/images/', null=True, blank=True)
    featured_image_url = models.URLField(blank=True, help_text='Use external image URL if no upload')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    views_count = models.PositiveIntegerField(default=0)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.CharField(max_length=300, blank=True)

    class Meta:
        verbose_name = 'News Article'
        verbose_name_plural = 'News Articles'
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_image_url(self):
        if self.featured_image:
            return self.featured_image.url
        return self.featured_image_url or '/static/images/news-placeholder.svg'


class Testimonial(TimeStampedModel):
    """Customer testimonials."""

    author_name = models.CharField(max_length=200)
    author_title = models.CharField(max_length=200, blank=True)
    author_company = models.CharField(max_length=200, blank=True)
    author_avatar = models.FileField(upload_to='testimonials/', null=True, blank=True)
    author_avatar_url = models.URLField(blank=True)
    rating = models.PositiveSmallIntegerField(default=5)
    quote = models.TextField()
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Testimonial'
        verbose_name_plural = 'Testimonials'
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.author_name} — {self.author_company}"

    def get_avatar_url(self):
        if self.author_avatar:
            return self.author_avatar.url
        return self.author_avatar_url or '/static/images/default-avatar.svg'


class Partner(TimeStampedModel):
    """Business partners and clients logos."""

    name = models.CharField(max_length=200)
    logo = models.FileField(upload_to='partners/', null=True, blank=True)
    logo_url = models.URLField(blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Partner'
        verbose_name_plural = 'Partners'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_logo_url(self):
        if self.logo:
            return self.logo.url
        return self.logo_url


class ContactRequest(TimeStampedModel):
    """Contact form submissions."""

    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('spam', 'Spam'),
    ]

    SUBJECT_CHOICES = [
        ('general', 'Umumiy savol'),
        ('quote', 'Narx so\'rovi'),
        ('support', 'Mijoz yordami'),
        ('partnership', 'Hamkorlik'),
        ('complaint', 'Shikoyat'),
        ('careers', 'Ish o\'rinlari'),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=200, blank=True)
    subject = models.CharField(max_length=30, choices=SUBJECT_CHOICES, default='general')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    assigned_to = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_contacts'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = 'Contact Request'
        verbose_name_plural = 'Contact Requests'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.get_subject_display()} ({self.status})"


class TeamMember(TimeStampedModel):
    """Company team members for About page."""

    name = models.CharField(max_length=200)
    title = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    photo = models.FileField(upload_to='team/', null=True, blank=True)
    photo_url = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    email = models.EmailField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_leadership = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Team Member'
        verbose_name_plural = 'Team Members'
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name} — {self.title}"

    def get_photo_url(self):
        if self.photo:
            return self.photo.url
        return self.photo_url or '/static/images/default-avatar.svg'


class Achievement(TimeStampedModel):
    """Company milestones for About timeline."""

    year = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True, help_text='Bootstrap icon class')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Achievement'
        verbose_name_plural = 'Achievements'
        ordering = ['year', 'order']

    def __str__(self):
        return f"{self.year} — {self.title}"
