from django.contrib import admin

from .models import Article, Faq, Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("created_at", "masked_name", "kind", "rating", "short_text", "is_published", "is_featured")
    list_editable = ("is_published", "is_featured")
    list_filter = ("is_published", "kind", "rating")
    search_fields = ("name", "text")
    readonly_fields = ("agreed_to_publish",)
    actions = ["approve", "hide"]

    @admin.display(description="내용")
    def short_text(self, obj):
        return obj.text[:40] + ("…" if len(obj.text) > 40 else "")

    @admin.display(description="이름")
    def masked_name(self, obj):
        return f"{obj.name} ({obj.masked_name})"

    @admin.action(description="선택한 후기 공개하기")
    def approve(self, request, queryset):
        n = queryset.filter(agreed_to_publish=True).update(is_published=True)
        self.message_user(request, f"후기 {n}개를 공개했습니다. (공개 동의한 후기만)")

    @admin.action(description="선택한 후기 숨기기")
    def hide(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "published_at", "is_published")
    list_editable = ("is_published",)
    list_filter = ("category", "is_published")
    search_fields = ("title", "summary", "body")
    date_hierarchy = "published_at"


@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = ("question", "category", "order", "is_published")
    list_editable = ("order", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("question", "answer")
