from django.db import models
from django.urls import reverse
from django.utils import timezone


class ReviewQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Review(models.Model):
    """손님이 남기고 운영자가 승인한 후기. 지어낸 후기는 넣지 않는다."""

    class Kind(models.TextChoices):
        CONSULTING = "consulting", "상담 후기"
        COURSE = "course", "수강 후기"

    kind = models.CharField("종류", max_length=20, choices=Kind.choices, default=Kind.CONSULTING)
    service = models.ForeignKey("consulting.Service", verbose_name="받은 상담", on_delete=models.SET_NULL,
                                null=True, blank=True)
    course = models.ForeignKey("academy.Course", verbose_name="들은 과정", on_delete=models.SET_NULL,
                               null=True, blank=True)
    name = models.CharField("이름", max_length=20, help_text="공개 시 '김**'처럼 가려서 보입니다.")
    rating = models.PositiveSmallIntegerField("별점", choices=[(i, "★" * i) for i in range(5, 0, -1)], default=5)
    text = models.TextField("후기 내용")
    agreed_to_publish = models.BooleanField("공개 동의", default=False)
    is_published = models.BooleanField("공개", default=False, help_text="체크해야 사이트에 보입니다.")
    is_featured = models.BooleanField("메인에 보이기", default=False)
    created_at = models.DateTimeField("작성일", default=timezone.now)

    objects = ReviewQuerySet.as_manager()

    class Meta:
        verbose_name = "후기"
        verbose_name_plural = "후기"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.masked_name} · {self.get_kind_display()}"

    @property
    def masked_name(self):
        n = self.name.strip()
        if len(n) <= 1:
            return n + "*"
        return n[0] + "*" * (len(n) - 1)

    @property
    def subject(self):
        return self.service or self.course


class ArticleQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True, published_at__lte=timezone.now())


class Article(models.Model):
    class Category(models.TextChoices):
        SAJU = "saju", "사주명리"
        TAROT = "tarot", "타로"
        NUMEROLOGY = "numerology", "수비학"
        DREAM = "dream", "꿈·해몽"
        MIND = "mind", "마음 이야기"
        NOTICE = "notice", "소식·공지"

    title = models.CharField("제목", max_length=100)
    category = models.CharField("분류", max_length=20, choices=Category.choices)
    summary = models.CharField("요약", max_length=160, help_text="목록과 검색 결과에 보이는 한두 문장")
    body = models.TextField(
        "본문",
        help_text="빈 줄로 문단을 나눕니다. 줄 맨 앞에 '## '를 붙이면 소제목이 됩니다.",
    )
    cover = models.ImageField("대표 이미지", upload_to="articles/", blank=True)
    is_published = models.BooleanField("공개", default=True)
    published_at = models.DateTimeField("게시일", default=timezone.now)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        verbose_name = "칼럼"
        verbose_name_plural = "칼럼"
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("content:article", args=[self.pk])


class FaqQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Faq(models.Model):
    class Category(models.TextChoices):
        CONSULTING = "consulting", "상담"
        COURSE = "course", "교육"
        FREE = "free", "무료 운세·만세력"

    category = models.CharField("분류", max_length=20, choices=Category.choices)
    question = models.CharField("질문", max_length=150)
    answer = models.TextField("답변")
    is_published = models.BooleanField("공개", default=True)
    order = models.PositiveIntegerField("순서", default=0)

    objects = FaqQuerySet.as_manager()

    class Meta:
        verbose_name = "자주 묻는 질문"
        verbose_name_plural = "자주 묻는 질문"
        ordering = ["category", "order", "id"]

    def __str__(self):
        return self.question
