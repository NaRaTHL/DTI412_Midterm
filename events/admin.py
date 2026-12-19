from django.contrib import admin

from .models import Category, Event


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "organizer", "starts_at", "is_active")
    list_filter = ("is_active", "category")
    list_select_related = ("category", "organizer")
    search_fields = ("title", "organizer__email")
    filter_horizontal = ("attendees",)
