from django.contrib import admin

from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "duration", "price", "start_date", "mode", "is_published", "order")
    list_editable = ("price", "start_date", "is_published", "order")
    list_filter = ("category", "mode", "is_published")
    search_fields = ("title", "summary", "curriculum")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "target", "summary")}),
        ("일정·비용 (수강료는 운영 참고용이며 사이트에는 '수강료 문의'로만 나옵니다)", {"fields": ("duration", "price", "capacity", "start_date", "mode", "materials_included", "certificate")}),
        ("내용", {"fields": ("curriculum", "description")}),
        ("공개 설정", {"fields": ("is_published", "order")}),
    )
