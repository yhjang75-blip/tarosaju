import datetime as dt
import random

from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from lunar_python import Solar

from . import engine as E

H, B = E.STEMS_HANJA, E.BRANCHES_HANJA


def gz(stem, branch):
    return H[stem] + B[branch]


def calc(y, mo, d, h=12, mi=0, gender="M", **kw):
    kw.setdefault("longitude", None)
    return E.calculate(E.BirthInput(dt.datetime(y, mo, d, h, mi), gender, **kw), today=dt.date(2026, 12, 9))


def pillars(r):
    return [gz(p.stem, p.branch) for p in r.pillars]


class CrossCheckTests(SimpleTestCase):
    """검증된 lunar_python 라이브러리와 사주 네 기둥을 대조한다 (같은 시간대·보정 없음 조건)."""

    def test_random_moments_match_reference(self):
        rng = random.Random(7)
        start = dt.datetime(1901, 3, 1)
        span = int((dt.datetime(2099, 11, 1) - start).total_seconds())
        for i in range(600):
            t = start + dt.timedelta(seconds=rng.randrange(span))
            if i % 3 == 0:  # 절입 직전·직후
                j = rng.choice(E._jie_of_table_year(t.year))
                t = j.utc.astimezone(E.BEIJING).replace(tzinfo=None) + dt.timedelta(minutes=rng.choice([-2, 2]))
            if i % 5 == 0:
                t = t.replace(hour=23)
            for mode, sect in ((E.JASI_NEXT_DAY, 1), (E.JASI_YAJASI, 2)):
                r = E.calculate(E.BirthInput(t, "F", tz=E.BEIJING, longitude=None, jasi_mode=mode))
                ec = Solar.fromYmdHms(t.year, t.month, t.day, t.hour, t.minute, t.second).getLunar().getEightChar()
                ec.setSect(sect)
                with self.subTest(t=t, mode=mode):
                    self.assertEqual(pillars(r), [ec.getTime(), ec.getDay(), ec.getMonth(), ec.getYear()])


class KoreanCaseTests(SimpleTestCase):
    def test_ipchun_2024_boundary_in_kst(self):
        # 2024년 입춘: 2월 4일 17:27 (한국 시각)
        before = calc(2024, 2, 4, 17, 20)
        after = calc(2024, 2, 4, 17, 30)
        self.assertEqual(pillars(before)[2:], ["乙丑", "癸卯"])
        self.assertEqual(pillars(after)[2:], ["丙寅", "甲辰"])

    def test_longitude_correction_does_not_move_jie(self):
        r = calc(2024, 2, 4, 17, 30, longitude=126.98)
        self.assertEqual(pillars(r)[2:], ["丙寅", "甲辰"])

    def test_known_day_pillar(self):
        self.assertEqual(pillars(calc(2000, 1, 1))[1], "戊午")

    def test_seoul_correction_changes_hour(self):
        self.assertEqual(calc(2000, 1, 1, 1, 10).pillars[0].branch, 1)  # 丑시
        r = calc(2000, 1, 1, 1, 10, longitude=126.98)
        self.assertEqual(r.pillars[0].branch, 0)  # 보정 후 00:38 → 子시
        self.assertEqual(r.correction_minutes, -32)

    def test_dst_1988(self):
        r = calc(1988, 7, 1, 0, 30)  # 서머타임 → 표준시 6월 30일 23:30
        self.assertTrue(r.dst_applied)
        self.assertEqual(r.standard_clock, dt.datetime(1988, 6, 30, 23, 30))
        self.assertEqual(r.pillars[0].branch, 0)
        self.assertEqual(r.pillars[1].index, E.day_ganzhi(dt.date(1988, 7, 1)))
        yajasi = calc(1988, 7, 1, 0, 30, jasi_mode=E.JASI_YAJASI)
        self.assertEqual(yajasi.pillars[1].index, E.day_ganzhi(dt.date(1988, 6, 30)))

    def test_utc_0830_era_correction(self):
        self.assertEqual(calc(1957, 3, 1, 12, longitude=126.98).correction_minutes, -2)

    def test_unknown_hour_has_three_pillars(self):
        r = E.calculate(E.BirthInput(dt.datetime(1990, 5, 5, 12), "F", hour_known=False, longitude=None))
        self.assertEqual([p.key for p in r.pillars], ["day", "month", "year"])
        self.assertEqual(sum(r.elements.values()), 6)

    def test_daeun(self):
        r = calc(1990, 5, 5, 10, gender="M")  # 庚午년 양남 → 순행
        self.assertTrue(r.daeun_forward)
        self.assertEqual(len(r.daeun), 10)
        self.assertTrue(1 <= r.daeun_number <= 10)
        self.assertEqual(sum(1 for d in r.daeun if d.current), 1)
        self.assertFalse(calc(1990, 5, 5, 10, gender="F").daeun_forward)

    def test_wolun_has_twelve_months_with_one_current(self):
        r = calc(1990, 5, 5)
        self.assertEqual(len(r.wolun), 12)
        self.assertEqual(sum(1 for w in r.wolun if w.current), 1)
        self.assertEqual(r.wolun[0].branch, 2)  # 寅월부터


class RuleTests(SimpleTestCase):
    def test_ten_gods(self):
        cases = {6: "편관", 7: "정관", 2: "식신", 3: "상관", 4: "편재", 5: "정재", 8: "편인", 9: "정인", 0: "비견", 1: "겁재"}
        for other, name in cases.items():
            self.assertEqual(E.ten_god(0, other), name)  # 甲 일간 기준

    def test_twelve_stages(self):
        self.assertEqual(E.twelve_stage(0, 11), "장생")  # 甲 亥
        self.assertEqual(E.twelve_stage(0, 3), "제왕")   # 甲 卯
        self.assertEqual(E.twelve_stage(1, 6), "장생")   # 乙 午
        self.assertEqual(E.twelve_stage(1, 2), "제왕")   # 乙 寅

    def test_gongmang(self):
        self.assertEqual(E.gongmang(0, 0), (10, 11))  # 甲子 → 戌亥
        self.assertEqual(E.gongmang(0, 10), (8, 9))   # 甲戌 → 申酉

    def test_cheoneul_gwiin_marked(self):
        r = calc(2000, 1, 1, 12)  # 戊午일 → 귀인 丑未
        self.assertEqual(r.gwiin_branches, (1, 7))
        month = next(p for p in r.pillars if p.key == "month")  # 丙子월
        self.assertFalse(month.gwiin)
        for p in r.pillars:
            self.assertEqual(p.gwiin, p.branch in (1, 7))
            self.assertEqual("천을귀인" in p.sinsal, p.gwiin)

    def test_lunar_conversion(self):
        self.assertEqual(E.lunar_to_solar(2023, 2, 15, True), dt.date(2023, 4, 5))
        self.assertIsNone(E.lunar_to_solar(2024, 2, 1, True))  # 2024년엔 윤2월이 없다
        self.assertEqual(E.solar_to_lunar(dt.date(2024, 2, 10)), (2024, 1, 1, False))


class ManseViewTests(TestCase):
    def post(self, **kw):
        data = {"gender": "F", "calendar": "solar", "year": "1990", "month": "5", "day": "5",
                "hour": "10", "minute": "30", "city": "seoul", "correction": "on", "jasi_mode": "next_day"}
        data.update(kw)
        return self.client.post(reverse("manse:manse"), data)

    def test_form_page(self):
        res = self.client.get(reverse("manse:manse"))
        self.assertContains(res, "만세력 보기")
        self.assertContains(res, "일진")

    def test_result_page(self):
        res = self.post(name="테스트")
        self.assertContains(res, "테스트님의 사주 만세력")
        self.assertContains(res, "천을귀인")
        self.assertContains(res, "대운수")
        self.assertContains(res, "<th scope=\"col\">시주</th>", html=False)
        self.assertEqual(res.headers.get("Cache-Control", "").count("no-store"), 1)

    def test_unknown_hour(self):
        res = self.post(hour="")
        self.assertNotContains(res, "<th scope=\"col\">시주</th>", html=False)
        self.assertContains(res, "시주를 빼고")

    def test_lunar_input(self):
        res = self.post(calendar="lunar_leap", year="2023", month="2", day="15")
        self.assertContains(res, "양력 2023년 4월 5일")

    def test_invalid_lunar_leap(self):
        res = self.post(calendar="lunar_leap", year="2024", month="2", day="1")
        self.assertContains(res, "음력으로 없는 날짜")

    def test_invalid_solar(self):
        res = self.post(month="2", day="30")
        self.assertContains(res, "없는 날짜")

    def test_nothing_is_stored(self):
        from contact.models import Inquiry

        self.post()
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_convert(self):
        res = self.client.get(reverse("manse:convert"), {"direction": "s2l", "year": "2024", "month": "2", "day": "10"})
        self.assertContains(res, "음력 <strong>2024년 1월 1일")
        res = self.client.get(reverse("manse:convert"), {"direction": "l2s", "year": "2023", "month": "2", "day": "15", "leap": "on"})
        self.assertContains(res, "2023년 4월 5일")
