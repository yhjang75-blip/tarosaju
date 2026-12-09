from django.db import models
from django.urls import reverse


class CourseQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Course(models.Model):
    class Category(models.TextChoices):
        TAROT = "tarot", "타로"
        SAJU = "saju", "사주명리"
        NUMEROLOGY = "numerology", "수비학"
        PRO = "pro", "상담가 양성"

    class Mode(models.TextChoices):
        OFFLINE = "offline", "오프라인"
        ONLINE = "online", "온라인"
        HYBRID = "hybrid", "온·오프라인 병행"

    title = models.CharField("과정 이름", max_length=60)
    slug = models.SlugField("주소용 이름(영문)", unique=True, help_text="예: tarot-basic")
    category = models.CharField("분류", max_length=20, choices=Category.choices)
    target = models.CharField("대상", max_length=60, help_text="예: 처음 배우는 분")
    summary = models.CharField("한 줄 요약", max_length=150)
    duration = models.CharField("기간", max_length=60, help_text="예: 4주 (주 1회, 2시간)")
    price = models.PositiveIntegerField("수강료(원)")
    capacity = models.PositiveIntegerField("정원(명)", null=True, blank=True)
    start_date = models.DateField("개강일", null=True, blank=True, help_text="비우면 '개강일 문의'로 표시")
    mode = models.CharField("수업 방식", max_length=20, choices=Mode.choices, default=Mode.OFFLINE)
    materials_included = models.BooleanField("교재 포함", default=True)
    certificate = models.BooleanField("수료증 발급", default=True)
    curriculum = models.TextField(
        "커리큘럼", help_text="한 줄에 한 회차씩 적어 주세요. 예: 1주차 - 타로의 구조와 역사"
    )
    description = models.TextField("상세 설명", blank=True)
    is_published = models.BooleanField("공개", default=True)
    order = models.PositiveIntegerField("순서", default=0, help_text="작은 숫자가 먼저 나옵니다.")

    objects = CourseQuerySet.as_manager()

    class Meta:
        verbose_name = "교육 과정"
        verbose_name_plural = "교육 과정"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("academy:detail", args=[self.slug])

    def curriculum_lines(self):
        return [line.strip() for line in self.curriculum.splitlines() if line.strip()]
