from django.db import models
from django.templatetags.static import static


class SingletonModel(models.Model):
    """사이트 전체에 하나만 있는 설정용 모델."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class SiteSetting(SingletonModel):
    site_name = models.CharField("사이트 이름", max_length=50, default="비취연")
    tagline = models.CharField(
        "한 줄 소개",
        max_length=120,
        default="사주·타로·수비학으로 마음의 길을 함께 찾습니다",
    )
    hero_text = models.TextField(
        "메인 소개 문단",
        default=(
            "답답한 마음, 앞이 보이지 않는 선택의 순간.\n"
            "사주명리와 타로, 수비학, 그리고 심리상담으로 지금 내 자리를 차분히 살펴봅니다."
        ),
    )

    name_hanja = models.CharField(
        "상호 한자", max_length=20, blank=True, default="翡翠淵",
        help_text="상호 이야기 위에 작게 표시됩니다. 비워 두면 숨겨집니다.",
    )
    name_story = models.TextField(
        "상호 이야기",
        blank=True,
        default=(
            "보석 비취(翡翠)에서 영감을 받은 이름으로, 비취처럼 맑고 고귀한 연못(淵)을 뜻합니다.\n"
            "깊은 연못이 맑은 물을 고요히 품듯, 이곳을 찾아 주신 한 분 한 분과의 만남을 "
            "귀하고 아름다운 인연(緣)으로 소중히 여기겠습니다.\n"
            "맑은 물이 차오르듯 좋은 기운과 복이 가득 깃들기를 바라는 마음을 담았습니다."
        ),
        help_text="메인과 상담가 소개 페이지에 나오는 상호 뜻풀이. 비워 두면 숨겨집니다.",
    )

    naver_booking_url = models.URLField(
        "네이버 예약 링크",
        blank=True,
        help_text="네이버 스마트플레이스 예약 페이지 주소. 비워 두면 '예약 준비 중'으로 표시됩니다.",
    )
    kakao_channel_url = models.URLField(
        "카카오톡 채널 링크",
        blank=True,
        help_text="예: https://pf.kakao.com/_xxxxx/chat  비워 두면 버튼이 숨겨집니다.",
    )

    phone = models.CharField("전화번호", max_length=30, blank=True, default="010-3691-2957")
    email = models.EmailField("이메일", blank=True)
    address = models.CharField("상담실 주소", max_length=200, blank=True)
    business_hours = models.CharField(
        "상담 가능 시간", max_length=100, default="평일 10:00 ~ 20:00 (예약제)"
    )

    instagram_url = models.URLField("인스타그램", blank=True)
    blog_url = models.URLField("블로그", blank=True)
    youtube_url = models.URLField("유튜브", blank=True)

    business_name = models.CharField("상호", max_length=50, blank=True)
    business_number = models.CharField("사업자등록번호", max_length=30, blank=True)
    privacy_officer = models.CharField(
        "개인정보 보호책임자", max_length=50, blank=True, help_text="이름과 연락처"
    )

    google_verification = models.CharField(
        "구글 서치콘솔 확인 코드", max_length=100, blank=True,
        help_text="구글 서치콘솔에서 받은 HTML 태그의 content 값만 붙여 넣으세요.",
    )
    naver_verification = models.CharField(
        "네이버 서치어드바이저 확인 코드", max_length=100, blank=True,
        help_text="네이버 서치어드바이저에서 받은 HTML 태그의 content 값만 붙여 넣으세요.",
    )

    manse_longitude_correction = models.BooleanField(
        "만세력: 출생지 경도 보정 기본 사용",
        default=True,
        help_text="켜면 서울 기준 약 -32분처럼 실제 태양 시각으로 일주·시주를 계산합니다. 방문자가 화면에서 바꿀 수 있습니다.",
    )
    manse_jasi_mode = models.CharField(
        "만세력: 자시(23시~1시) 처리",
        max_length=20,
        choices=[
            ("next_day", "23시부터 다음날 일주 (조자시·야자시 구분 안 함)"),
            ("yajasi", "야자시 적용 (23시대는 당일 일주, 시주만 다음날 기준)"),
        ],
        default="next_day",
    )
    manse_year_gwiin = models.BooleanField(
        "만세력: 연간 기준 천을귀인도 표시", default=False,
        help_text="끄면 일간 기준 천을귀인만 표시합니다.",
    )

    class Meta:
        verbose_name = "사이트 설정"
        verbose_name_plural = "사이트 설정"

    def __str__(self):
        return "사이트 설정"

    @property
    def sns_urls(self):
        return [u for u in (self.instagram_url, self.blog_url, self.youtube_url) if u]

    @property
    def has_booking(self):
        return bool(self.naver_booking_url or self.kakao_channel_url)


class Profile(SingletonModel):
    name = models.CharField("이름(활동명)", max_length=30, default="마스터 은비")
    title = models.CharField(
        "직함", max_length=60, default="사주명리 상담가 · 타로 리더 · 수비학 · 심리상담사"
    )
    photo = models.ImageField("사진", upload_to="profile/", blank=True)
    intro = models.TextField(
        "소개글",
        default=(
            "사주는 정해진 운명을 읽는 도구가 아니라, 나를 이해하는 지도라고 믿습니다.\n"
            "타고난 기질과 지금의 흐름을 함께 살펴보고, 마음이 조금 가벼워지는 시간을 만들어 드립니다."
        ),
    )
    philosophy = models.TextField(
        "상담 철학",
        default=(
            "겁주지 않습니다. 좋은 것도 어려운 것도 솔직하게, 그러나 따뜻하게 말씀드립니다.\n"
            "결정은 늘 내담자의 몫입니다. 저는 선택에 필요한 시야를 넓혀 드립니다.\n"
            "상담 내용은 철저히 비밀로 지킵니다."
        ),
    )
    career = models.TextField(
        "경력", help_text="한 줄에 하나씩 적어 주세요.", default=(
            "사주명리 상담 경력 10년 이상 (예시)\n"
            "타로 상담 및 강의 경력 (예시)\n"
            "심리상담 관련 활동 (예시)"
        )
    )
    certifications = models.TextField(
        "자격", help_text="한 줄에 하나씩 적어 주세요.", default=(
            "심리상담사 자격 (예시)\n"
            "타로 지도사 자격 (예시)"
        )
    )

    class Meta:
        verbose_name = "상담가 소개"
        verbose_name_plural = "상담가 소개"

    def __str__(self):
        return self.name

    @property
    def photo_url(self):
        """관리자 페이지에서 올린 사진이 있으면 그것을, 없으면 사이트에 들어 있는 기본 사진을 쓴다.
        Render 무료 서버는 올린 파일이 재시작 때 지워지므로, 기본 사진은 static/img/profile.jpg로 코드에 넣어 둔다."""
        if self.photo:
            return self.photo.url
        return static("img/profile.jpg")

    @property
    def avatar_url(self):
        """동그란 얼굴 사진용. 올린 사진이 있으면 그것을, 없으면 얼굴 부분만 자른 기본 사진을 쓴다."""
        if self.photo:
            return self.photo.url
        return static("img/profile-face.jpg")

    def career_lines(self):
        return [line.strip() for line in self.career.splitlines() if line.strip()]

    def certification_lines(self):
        return [line.strip() for line in self.certifications.splitlines() if line.strip()]
