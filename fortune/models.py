from django.db import models

TEN_GODS = ["비견", "겁재", "식신", "상관", "편재", "정재", "편관", "정관", "편인", "정인"]


class FortuneMessage(models.Model):
    class Kind(models.TextChoices):
        BIGYEON = "비견", "비견 (나와 같은 기운)"
        GEOPJAE = "겁재", "겁재 (나와 같은 기운·경쟁)"
        SIKSIN = "식신", "식신 (여유·표현)"
        SANGGWAN = "상관", "상관 (재치·변화)"
        PYEONJAE = "편재", "편재 (활동·큰 재물)"
        JEONGJAE = "정재", "정재 (성실·안정 재물)"
        PYEONGWAN = "편관", "편관 (책임·도전)"
        JEONGGWAN = "정관", "정관 (명예·신뢰)"
        PYEONIN = "편인", "편인 (직관·공부)"
        JEONGIN = "정인", "정인 (도움·배움)"
        HAP = "hap", "일지와 합 (인연·협력)"
        CHUNG = "chung", "일지와 충 (변화·변수)"

    class Period(models.TextChoices):
        TODAY = "today", "오늘의 운세"
        MONTH = "month", "이번 달 운세"

    kind = models.CharField(
        "기운", max_length=10, choices=Kind.choices,
        help_text="방문자의 일간과 오늘(또는 이번 달) 천간의 관계(십신)입니다. 합·충은 오늘 운세에 덧붙는 한 줄입니다.",
    )
    period = models.CharField("구분", max_length=10, choices=Period.choices, default=Period.TODAY)
    text = models.TextField("문구", help_text="2문장 안팎으로 짧고 따뜻하게 써 주세요.")
    is_active = models.BooleanField("사용", default=True)

    class Meta:
        verbose_name = "운세 문구"
        verbose_name_plural = "운세 문구"
        ordering = ["period", "kind", "id"]

    def __str__(self):
        return f"[{self.get_period_display()}·{self.kind}] {self.text[:30]}"


class DreamEntry(models.Model):
    class Category(models.TextChoices):
        ANIMAL = "animal", "동물"
        PERSON = "person", "사람"
        NATURE = "nature", "자연"
        BODY = "body", "몸"
        ACTION = "action", "행동"
        OBJECT = "object", "물건"
        PLACE = "place", "장소"

    class Verdict(models.TextChoices):
        GOOD = "good", "길몽"
        NEUTRAL = "neutral", "중립"
        BAD = "bad", "주의"

    keyword = models.CharField("꿈 이름", max_length=40, unique=True, help_text="예: 뱀, 이빨 빠지는")
    aliases = models.CharField(
        "다른 표현", max_length=200, blank=True,
        help_text="쉼표로 구분. 검색에 쓰입니다. 예: 구렁이, 뱀에게 물리는",
    )
    category = models.CharField("분류", max_length=10, choices=Category.choices)
    verdict = models.CharField("길흉", max_length=10, choices=Verdict.choices, default=Verdict.NEUTRAL)
    meaning = models.TextField("풀이")
    advice = models.CharField("한 줄 조언", max_length=120, blank=True)
    is_published = models.BooleanField("공개", default=True)
    is_popular = models.BooleanField("많이 찾는 꿈", default=False, help_text="꿈풀이 첫 화면에 보입니다.")

    class Meta:
        verbose_name = "꿈풀이"
        verbose_name_plural = "꿈풀이 사전"
        ordering = ["keyword"]

    def __str__(self):
        return f"{self.keyword} 꿈"

    def alias_list(self):
        return [a.strip() for a in self.aliases.split(",") if a.strip()]


class NumerologyNumber(models.Model):
    class Number(models.IntegerChoices):
        N1, N2, N3, N4, N5, N6, N7, N8, N9 = 1, 2, 3, 4, 5, 6, 7, 8, 9
        N11 = 11, "11 (마스터 넘버)"
        N22 = 22, "22 (마스터 넘버)"
        N33 = 33, "33 (마스터 넘버)"

    number = models.PositiveSmallIntegerField("숫자", choices=Number.choices, unique=True)
    title = models.CharField("별칭", max_length=40, help_text="예: 시작하는 사람")
    keywords = models.CharField("키워드", max_length=60, help_text="예: 독립 · 추진력 · 개척")
    meaning = models.TextField("성향 풀이", help_text="생명수·탄생일 수로 나왔을 때 보여 주는 글입니다.")
    advice = models.CharField("한 줄 조언", max_length=120, blank=True)
    year_text = models.TextField(
        "개인 해 풀이", blank=True,
        help_text="올해의 개인 해 숫자로 나왔을 때 보여 주는 글입니다. 마스터 넘버(11·22·33)는 비워 두세요.",
    )

    class Meta:
        verbose_name = "수비학 풀이"
        verbose_name_plural = "수비학 풀이"
        ordering = ["number"]

    def __str__(self):
        return f"{self.number} · {self.title}"
