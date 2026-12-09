from django.contrib import admin

from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("created_at", "name", "phone", "kind", "service", "course", "contact_method", "status")
    list_display_links = ("created_at", "name")
    list_editable = ("status",)
    list_filter = ("status", "kind", "created_at")
    search_fields = ("name", "phone", "email", "message")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at", "privacy_agreed")
    fieldsets = (
        ("처리", {"fields": ("status", "admin_memo")}),
        ("문의자", {"fields": ("name", "phone", "email", "contact_method", "preferred_time")}),
        ("문의 내용", {"fields": ("kind", "service", "course", "message")}),
        ("기록", {"fields": ("privacy_agreed", "created_at")}),
    )

    def has_add_permission(self, request):
        return False
