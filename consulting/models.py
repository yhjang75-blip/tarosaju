from django.db import models


class ServiceQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Service(models.Model):
    class Category(models.TextChoices):
        TAROT = "tarot", "타로"
        SAJU = "saju", "사주"
        NUMEROLOGY = "numerology", "수비학"
        COMBINED = "combined", "통합 상담"
        PSYCHOLOGY = "psychology", "심리상담"

    category = models.CharField("분류", max_length=20, choices=Category.choices)
    name = models.CharField("상담 이름", max_length=60)
    duration = models.CharField("시간", max_length=30, help_text="예: 30분, 50분 × 4회")
    price = models.PositiveIntegerField("가격(원)")
    methods = models.CharField(
        "진행 방식", max_length=60, help_text="예: 대면 / 전화 / 화상"
    )
    description = models.TextField("설명", blank=True)
    is_featured = models.BooleanField("메인에 보이기", default=False)
    is_published = models.BooleanField("공개", default=True)
    order = models.PositiveIntegerField("순서", default=0, help_text="작은 숫자가 먼저 나옵니다.")

    objects = ServiceQuerySet.as_manager()

    class Meta:
        verbose_name = "상담 상품"
        verbose_name_plural = "상담 상품 / 가격표"
        ordering = ["order", "id"]

    def __str__(self):
        return self.name
