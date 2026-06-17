"""
Content App - Admin
"""
from django.contrib import admin
from .models import News, Testimonial, Partner, ContactRequest, TeamMember, Achievement


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'is_published', 'is_featured', 'published_at', 'views_count')
    list_filter = ('category', 'is_published', 'is_featured')
    search_fields = ('title', 'excerpt', 'body')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('views_count', 'created_at', 'updated_at')
    date_hierarchy = 'published_at'


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'author_company', 'rating', 'is_active', 'is_featured', 'order')
    list_filter = ('rating', 'is_active', 'is_featured')
    search_fields = ('author_name', 'author_company', 'quote')


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'website', 'is_active', 'order')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(ContactRequest)
class ContactRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'company', 'subject', 'status', 'created_at')
    list_filter = ('subject', 'status', 'created_at')
    search_fields = ('name', 'email', 'company', 'message')
    readonly_fields = ('ip_address', 'created_at')


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'title', 'is_leadership', 'is_active', 'order')
    list_filter = ('is_leadership', 'is_active')
    search_fields = ('name', 'title')


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('year', 'title', 'order')
    ordering = ('year', 'order')
