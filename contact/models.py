from django.db import models


class Inquiry(models.Model):
    class Kind(models.TextChoices):
        CONSULTING = "consulting", "상담 문의"
        VISIT = "visit", "출장·행사 상담 문의"
        COURSE = "course", "교육 문의"
        OTHER = "other", "기타"

    class ContactMethod(models.TextChoices):
        PHONE = "phone", "전화"
        SMS = "sms", "문자"
        KAKAO = "kakao", "카카오톡"
        EMAIL = "email", "이메일"

    class Status(models.TextChoices):
        NEW = "new", "새 문의"
        CONTACTED = "contacted", "연락함"
        BOOKED = "booked", "예약/등록 완료"
        CLOSED = "closed", "종료"

    kind = models.CharField("문의 종류", max_length=20, choices=Kind.choices, default=Kind.CONSULTING)
    service = models.ForeignKey(
        "consulting.Service", verbose_name="관심 상담", on_delete=models.SET_NULL, null=True, blank=True
    )
    course = models.ForeignKey(
        "academy.Course", verbose_name="관심 과정", on_delete=models.SET_NULL, null=True, blank=True
    )
    name = models.CharField("이름", max_length=30)
    phone = models.CharField("연락처", max_length=30)
    email = models.EmailField("이메일", blank=True)
    contact_method = models.CharField(
        "선호 연락 방법", max_length=20, choices=ContactMethod.choices, default=ContactMethod.PHONE
    )
    preferred_time = models.CharField("희망 일정", max_length=100, blank=True)
    message = models.TextField("문의 내용")
    privacy_agreed = models.BooleanField("개인정보 수집 동의", default=False)

    status = models.CharField("처리 상태", max_length=20, choices=Status.choices, default=Status.NEW)
    admin_memo = models.TextField("관리자 메모", blank=True)
    created_at = models.DateTimeField("접수일", auto_now_add=True)

    class Meta:
        verbose_name = "문의"
        verbose_name_plural = "문의 접수함"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} · {self.get_kind_display()}"
