import datetime as dt

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from manse import engine as E

from .logic import YUKHAP, daily_fortune, normalize, search_dreams
from .models import DreamEntry, FortuneMessage


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_sample_data", verbosity=0)


class FortuneLogicTests(SeededTestCase):
    def test_seed_counts(self):
        self.assertGreaterEqual(DreamEntry.objects.count(), 100)
        for kind in ["비견", "겁재", "식신", "상관", "편재", "정재", "편관", "정관", "편인", "정인"]:
            self.assertTrue(FortuneMessage.objects.filter(kind=kind, period="today").exists())
            self.assertTrue(FortuneMessage.objects.filter(kind=kind, period="month").exists())

    def test_same_person_same_day_is_stable(self):
        a = daily_fortune(dt.date(1990, 5, 5), dt.date(2026, 12, 9))
        b = daily_fortune(dt.date(1990, 5, 5), dt.date(2026, 12, 9))
        self.assertEqual(a, b)
        self.assertTrue(a["today_text"])
        self.assertTrue(a["month_text"])

    def test_today_god_matches_day_stems(self):
        birth, today = dt.date(2000, 1, 1), dt.date(2026, 12, 9)   # 戊午일생
        f = daily_fortune(birth, today)
        self.assertEqual(f["today_god"], E.ten_god(4, E.day_ganzhi(today) % 10))
        self.assertEqual(f["day_master_ko"], "무토")
        self.assertEqual(f["lucky_color"], "빨간색")  # 토를 생하는 화

    def test_hap_and_chung_sentence(self):
        birth = dt.date(2000, 1, 1)  # 일지 午
        base = dt.date(2026, 12, 1)
        for i in range(12):
            day = base + dt.timedelta(days=i)
            br = E.day_ganzhi(day) % 12
            f = daily_fortune(birth, day)
            if br == YUKHAP[6] or (6 - br) % 12 == 6:
                self.assertIsNotNone(f["extra_text"], day)
            else:
                self.assertIsNone(f["extra_text"], day)

    def test_inactive_messages_are_skipped(self):
        FortuneMessage.objects.filter(period="today").exclude(kind__in=["hap", "chung"]).update(is_active=False)
        self.assertIsNone(daily_fortune(dt.date(1990, 5, 5), dt.date(2026, 12, 9))["today_text"])


class DreamSearchTests(SeededTestCase):
    def test_normalize(self):
        self.assertEqual(normalize("뱀꿈"), "뱀")
        self.assertEqual(normalize("이빨 빠지는 꿈 해몽"), "이빨 빠지는")

    def test_exact_and_sentence_queries(self):
        self.assertEqual(search_dreams("뱀꿈")[0].keyword, "뱀")
        self.assertEqual(search_dreams("큰 뱀이 나를 무는 꿈")[0].keyword, "뱀")
        self.assertEqual(search_dreams("이가 빠지는 꿈")[0].keyword, "이빨 빠지는")
        self.assertEqual(search_dreams("전남친")[0].keyword, "전 애인")
        self.assertEqual(search_dreams("돌아가신 할머니")[0].keyword, "돌아가신 부모님")
        # 글자만 겹치는 엉뚱한 꿈은 나오지 않는다
        self.assertEqual([d.keyword for d in search_dreams("이가 빠지는 꿈")], ["이빨 빠지는"])
        self.assertEqual([d.keyword for d in search_dreams("개꿈")], ["강아지"])

    def test_category_and_empty(self):
        animals = search_dreams("", "animal", limit=100)
        self.assertTrue(animals and all(d.category == "animal" for d in animals))
        self.assertEqual(search_dreams("ㅋㅋㅋ외계인우주선"), [])

    def test_unpublished_hidden(self):
        DreamEntry.objects.filter(keyword="뱀").update(is_published=False)
        self.assertNotIn("뱀", [d.keyword for d in search_dreams("뱀")])


class FortuneViewTests(SeededTestCase):
    def test_today_form_and_result(self):
        self.assertContains(self.client.get(reverse("fortune:today")), "오늘의 운세 보기")
        res = self.client.post(reverse("fortune:today"), {"calendar": "solar", "year": "1990", "month": "5", "day": "5"})
        self.assertContains(res, "행운의 색")
        self.assertContains(res, "말띠")
        self.assertIn("no-store", res.headers.get("Cache-Control", ""))

    def test_today_lunar_and_invalid(self):
        res = self.client.post(reverse("fortune:today"), {"calendar": "lunar", "year": "1990", "month": "4", "day": "11"})
        self.assertContains(res, "행운의 숫자")
        res = self.client.post(reverse("fortune:today"), {"calendar": "solar", "year": "1990", "month": "2", "day": "30"})
        self.assertContains(res, "없는 날짜")

    def test_dream_pages(self):
        self.assertContains(self.client.get(reverse("fortune:dream")), "많이 찾는 꿈")
        self.assertContains(self.client.get(reverse("fortune:dream"), {"q": "돼지꿈"}), "돼지 꿈")
        self.assertContains(self.client.get(reverse("fortune:dream"), {"category": "place"}), "화장실 꿈")
        self.assertContains(self.client.get(reverse("fortune:dream"), {"q": "외계인우주선"}), "아직 사전에 없는 꿈")

    def test_home_links_are_live(self):
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, reverse("fortune:today"))
        self.assertContains(res, reverse("fortune:dream"))
        self.assertNotContains(res, "준비 중</p>")
