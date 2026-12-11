from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse

from .models import Profile, SiteSetting


class SingletonAdmin(admin.ModelAdmin):
    """목록 없이 바로 수정 화면으로 들어가는 관리자."""

    def has_add_permission(self, request):
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.load()
        opts = self.model._meta
        return redirect(reverse(f"admin:{opts.app_label}_{opts.model_name}_change", args=[obj.pk]))


@admin.register(SiteSetting)
class SiteSettingAdmin(SingletonAdmin):
    fieldsets = (
        ("기본 정보", {"fields": ("site_name", "tagline", "hero_text")}),
        ("상호 이야기", {"fields": ("name_hanja", "name_story")}),
        (
            "예약 연결 (계정 준비 후 링크만 붙여 넣으세요)",
            {"fields": ("naver_booking_url", "kakao_channel_url")},
        ),
        ("연락처", {"fields": ("phone", "email", "address", "business_hours")}),
        ("SNS", {"fields": ("instagram_url", "blog_url", "youtube_url")}),
        ("사업자 정보", {"fields": ("business_name", "business_number", "privacy_officer")}),
        (
            "검색 노출 (네이버·구글 등록 후 입력)",
            {"fields": ("google_verification", "naver_verification")},
        ),
        (
            "만세력 계산 기준",
            {"fields": ("manse_longitude_correction", "manse_jasi_mode", "manse_year_gwiin")},
        ),
    )


@admin.register(Profile)
class ProfileAdmin(SingletonAdmin):
    fields = ("name", "title", "photo", "intro", "philosophy", "career", "certifications")
