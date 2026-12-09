"""
예시 가격표, 교육 과정, 운세 문구, 꿈풀이 사전, 자주 묻는 질문, 칼럼을 넣는다.
후기는 실제 손님이 남긴 것만 써야 하므로 넣지 않는다.

    python manage.py load_sample_data

이미 같은 이름의 항목이 있으면 건너뛰므로 여러 번 실행해도 안전하다.
운영자가 관리자 페이지에서 고친 값은 덮어쓰지 않는다.
"""

from django.core.management.base import BaseCommand

from academy.models import Course
from consulting.models import Service
from core.models import Profile, SiteSetting
from content import seed_data as content_seed
from content.models import Article, Faq
from fortune import seed_data
from fortune.models import DreamEntry, FortuneMessage, NumerologyNumber
from fortune.numerology_seed import NUMBERS

SERVICES = [
    # (분류, 이름, 시간, 가격, 방식, 설명, 메인노출)
    ("tarot", "타로 간단 상담", "15분", 20000, "전화 / 카톡",
     "질문 1~2개를 빠르게 짚어 보는 상담입니다. 지금 당장 마음에 걸리는 한 가지가 있을 때 좋아요.", False),
    ("tarot", "타로 상담", "30분", 40000, "대면 / 전화 / 화상",
     "연애, 관계, 진로 고민을 카드로 펼쳐 보고 흐름과 선택지를 함께 살펴봅니다.", True),
    ("saju", "사주 기본 상담", "30분", 50000, "대면 / 전화 / 화상",
     "타고난 기질과 평생 운의 큰 흐름, 그리고 올해 운세를 정리해 드립니다.", True),
    ("saju", "사주 심층 상담", "60분", 100000, "대면 / 화상",
     "대운의 흐름 속에서 진로, 재물, 연애, 건강을 깊이 있게 풀어 드립니다.", False),
    ("saju", "궁합 상담 (2인)", "40분", 70000, "대면 / 전화 / 화상",
     "두 사람의 사주를 나란히 놓고 잘 맞는 점과 조심할 점을 살펴봅니다.", False),
    ("saju", "신년 운세 상담", "30분", 50000, "대면 / 전화 / 화상",
     "한 해의 흐름을 월별로 짚어 보고 미리 준비할 것을 알려 드립니다.", False),
    ("numerology", "수비학 상담", "30분", 40000, "대면 / 전화 / 화상",
     "생년월일과 이름의 숫자로 타고난 성향, 재능, 지금 지나고 있는 9년 주기의 자리를 살펴봅니다.", False),
    ("combined", "사주 + 수비학 통합 상담", "50분", 80000, "대면 / 화상",
     "사주로 타고난 기운과 대운을, 수비학으로 성향과 올해의 리듬을 함께 읽어 서로 비춰 봅니다.", False),
    ("combined", "사주 + 타로 통합 상담", "60분", 90000, "대면 / 화상",
     "사주로 큰 흐름을, 타로로 지금 마음과 가까운 미래를 함께 봅니다.", True),
    ("psychology", "심리상담", "50분", 70000, "대면 / 화상",
     "불안, 우울, 관계의 어려움 등 마음의 이야기를 안전하게 나누는 시간입니다.", True),
    ("psychology", "심리상담 4회 패키지", "50분 × 4회", 250000, "대면 / 화상",
     "꾸준한 변화를 원하시는 분께 권하는 회기 상담입니다.", False),
]

COURSES = [
    dict(
        slug="tarot-oneday", category="tarot", title="타로 원데이 클래스",
        target="타로를 처음 접하는 분", duration="1회 3시간", price=60000, capacity=8,
        summary="하루 만에 타로의 구조를 이해하고 직접 카드를 읽어 봅니다.",
        curriculum="타로의 역사와 구조\n메이저 아르카나 22장 맛보기\n한 장 뽑기·세 장 뽑기 실습\n서로 읽어 주기 체험",
        materials_included=True, certificate=False,
    ),
    dict(
        slug="tarot-basic", category="tarot", title="타로 입문",
        target="초보", duration="4주 (주 1회, 2시간)", price=300000, capacity=8,
        summary="78장 카드의 의미를 익히고 기본 스프레드로 리딩할 수 있게 됩니다.",
        curriculum=(
            "1주차 - 타로의 구조, 메이저 아르카나 (0~10)\n"
            "2주차 - 메이저 아르카나 (11~21)\n"
            "3주차 - 마이너 아르카나: 네 가지 슈트와 숫자의 의미\n"
            "4주차 - 코트 카드, 원 카드·쓰리 카드 스프레드 실습"
        ),
    ),
    dict(
        slug="tarot-practice", category="tarot", title="타로 실전 상담",
        target="타로 입문 수료자", duration="4주 (주 1회, 2시간)", price=400000, capacity=6,
        summary="실제 상담처럼 질문을 설계하고 스프레드를 읽는 연습을 합니다.",
        curriculum=(
            "1주차 - 좋은 질문 만들기, 켈틱 크로스 스프레드\n"
            "2주차 - 연애·관계 스프레드\n"
            "3주차 - 진로·선택 스프레드, 카드 조합 읽기\n"
            "4주차 - 상담 화법과 윤리, 실전 리딩 피드백"
        ),
    ),
    dict(
        slug="saju-basic", category="saju", title="사주명리 기초",
        target="초보", duration="8주 (주 1회, 2시간)", price=500000, capacity=10,
        summary="음양오행부터 사주팔자 세우기까지, 사주를 읽는 기본기를 다집니다.",
        curriculum=(
            "1주차 - 음양과 오행의 원리\n"
            "2주차 - 천간 10글자\n"
            "3주차 - 지지 12글자와 지장간\n"
            "4주차 - 만세력 보는 법, 사주팔자 세우기\n"
            "5주차 - 십신(1): 비겁·식상\n"
            "6주차 - 십신(2): 재성·관성·인성\n"
            "7주차 - 오행의 균형 읽기\n"
            "8주차 - 내 사주 직접 풀어 보기"
        ),
    ),
    dict(
        slug="saju-intermediate", category="saju", title="사주명리 중급",
        target="사주명리 기초 수료자", duration="8주 (주 1회, 2시간)", price=600000, capacity=10,
        summary="합·충·형과 용신, 대운·세운으로 시간의 흐름을 읽는 법을 배웁니다.",
        curriculum=(
            "1주차 - 천간합과 지지합\n"
            "2주차 - 충·형·파·해\n"
            "3주차 - 12운성과 신살(천을귀인 등)\n"
            "4주차 - 신강과 신약\n"
            "5주차 - 용신과 희신\n"
            "6주차 - 대운 읽기\n"
            "7주차 - 세운·월운 읽기\n"
            "8주차 - 사례 풀이 실습"
        ),
    ),
    dict(
        slug="numerology-oneday", category="numerology", title="수비학 원데이 클래스",
        target="숫자 풀이가 궁금한 분", duration="1회 3시간", price=60000, capacity=8,
        summary="내 생년월일로 생명수와 개인 해를 직접 계산하고 읽어 봅니다.",
        curriculum=(
            "수비학의 역사와 기본 원리\n"
            "1~9와 마스터 넘버(11·22·33)의 의미\n"
            "생명수·탄생일 수·개인 해 계산 실습\n"
            "사주와 함께 보는 법 맛보기"
        ),
        materials_included=True, certificate=False,
    ),
    dict(
        slug="counselor-pro", category="pro", title="상담가 양성 과정",
        target="사주·타로 중급 이상", duration="12주 (주 1회, 3시간)", price=1200000, capacity=6,
        mode="hybrid",
        summary="사주와 타로를 통합해 실제 상담을 할 수 있는 상담가로 성장합니다.",
        curriculum=(
            "1~2주차 - 사주·타로 통합 해석법\n"
            "3~4주차 - 상담 심리의 기초와 경청 기법\n"
            "5주차 - 상담 윤리와 위기 상황 대응\n"
            "6~9주차 - 주제별 실전 상담 실습 (연애, 진로, 재물, 가족)\n"
            "10~11주차 - 상호 상담 및 피드백\n"
            "12주차 - 상담실 운영과 창업 안내, 수료"
        ),
    ),
]


class Command(BaseCommand):
    help = "예시 상담 가격표, 교육 과정, 운세 문구, 꿈풀이, 수비학 풀이, 자주 묻는 질문, 칼럼을 넣습니다."

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty", action="store_true",
            help="항목마다 데이터가 하나도 없을 때만 넣습니다. 배포할 때 운영자가 지운 예시가 되살아나지 않게 합니다.",
        )

    def handle(self, *args, **options):
        SiteSetting.load()
        Profile.load()
        sections = [
            (Service, "상담 상품", self.services),
            (Course, "교육 과정", self.courses),
            (FortuneMessage, "운세 문구", self.fortunes),
            (DreamEntry, "꿈풀이", self.dreams),
            (NumerologyNumber, "수비학 풀이", self.numerology),
            (Faq, "자주 묻는 질문", self.faqs),
            (Article, "칼럼", self.articles),
        ]
        for model, label, loader in sections:
            if options["if_empty"] and model.objects.exists():
                self.stdout.write(f"{label}: 이미 데이터가 있어 건너뜀")
                continue
            self.stdout.write(f"{label} {loader()}개 추가")
        self.stdout.write(self.style.SUCCESS("완료"))

    def services(self):
        created = 0
        for order, (category, name, duration, price, methods, desc, featured) in enumerate(SERVICES):
            _, made = Service.objects.get_or_create(
                name=name,
                defaults=dict(category=category, duration=duration, price=price, methods=methods,
                              description=desc, is_featured=featured, order=order),
            )
            created += made
        return created

    def courses(self):
        created = 0
        for order, data in enumerate(COURSES):
            data = dict(data)
            slug = data.pop("slug")
            data.setdefault("order", order)
            _, made = Course.objects.get_or_create(slug=slug, defaults=data)
            created += made
        return created

    def fortunes(self):
        created = 0
        for period, table in (("today", seed_data.TODAY), ("month", seed_data.MONTH)):
            for kind, texts in table.items():
                for text in texts:
                    _, made = FortuneMessage.objects.get_or_create(kind=kind, period=period, text=text)
                    created += made
        return created

    def dreams(self):
        created = 0
        for keyword, aliases, category, verdict, meaning, advice, popular in seed_data.DREAMS:
            _, made = DreamEntry.objects.get_or_create(
                keyword=keyword,
                defaults=dict(aliases=aliases, category=category, verdict=verdict, meaning=meaning,
                              advice=advice, is_popular=popular),
            )
            created += made
        return created

    def numerology(self):
        created = 0
        for number, title, keywords, meaning, advice, year_text in NUMBERS:
            _, made = NumerologyNumber.objects.get_or_create(
                number=number,
                defaults=dict(title=title, keywords=keywords, meaning=meaning, advice=advice, year_text=year_text),
            )
            created += made
        return created

    def faqs(self):
        created = 0
        for order, (category, question, answer, published) in enumerate(content_seed.FAQS):
            _, made = Faq.objects.get_or_create(
                question=question,
                defaults=dict(category=category, answer=answer, is_published=published, order=order),
            )
            created += made
        return created

    def articles(self):
        created = 0
        for category, title, summary, body in content_seed.ARTICLES:
            _, made = Article.objects.get_or_create(
                title=title, defaults=dict(category=category, summary=summary, body=body),
            )
            created += made
        return created
