from django.contrib import admin

from .models import DreamEntry, FortuneMessage


@admin.register(FortuneMessage)
class FortuneMessageAdmin(admin.ModelAdmin):
    list_display = ("period", "kind", "text", "is_active")
    list_editable = ("is_active",)
    list_filter = ("period", "kind", "is_active")
    search_fields = ("text",)


@admin.register(DreamEntry)
class DreamEntryAdmin(admin.ModelAdmin):
    list_display = ("keyword", "category", "verdict", "is_popular", "is_published")
    list_editable = ("verdict", "is_popular", "is_published")
    list_filter = ("category", "verdict", "is_popular", "is_published")
    search_fields = ("keyword", "aliases", "meaning")
    fields = ("keyword", "aliases", "category", "verdict", "meaning", "advice", "is_popular", "is_published")
