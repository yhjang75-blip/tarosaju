from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "duration", "price", "methods", "is_featured", "is_published", "order")
    list_editable = ("price", "is_featured", "is_published", "order")
    list_filter = ("category", "is_published")
    search_fields = ("name", "description")
