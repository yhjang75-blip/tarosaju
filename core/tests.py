from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from academy.models import Course
from consulting.models import Service
from contact.models import Inquiry
from core.models import SiteSetting


class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_sample_data", verbosity=0)

    def test_sample_data_is_idempotent(self):
        call_command("load_sample_data", verbosity=0)
        self.assertEqual(Service.objects.count(), 11)
        self.assertEqual(Course.objects.count(), 7)

    def test_public_pages_render(self):
        urls = [
            reverse("core:home"),
            reverse("core:about"),
            reverse("core:privacy"),
            reverse("consulting:list"),
            reverse("academy:list"),
            reverse("academy:detail", args=["saju-basic"]),
            reverse("contact:inquiry"),
            reverse("contact:done"),
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_home_shows_new_name_and_numerology(self):
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, "비취연")
        self.assertNotContains(res, "별빛 상담소")
        self.assertContains(res, "수비학")
        self.assertContains(res, "사주명리")
        self.assertContains(res, reverse("fortune:numerology"))

    def test_master_eunbi_phone_visit_and_name_story(self):
        home = self.client.get(reverse("core:home"))
        self.assertContains(home, "마스터 은비")
        self.assertNotContains(home, "비취연 선생님")
        self.assertContains(home, 'href="tel:01036912957"')
        self.assertContains(home, "010-3691-2957")
        self.assertContains(home, "출장 상담")
        self.assertContains(home, "기관·행사")
        self.assertContains(home, "翡翠淵")
        self.assertContains(home, "인연")
        self.assertContains(home, "#name-story")
        self.assertContains(self.client.get(reverse("core:about")), "id=\"name-story\"")
        for url in (reverse("core:about"), reverse("consulting:list")):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), "출장 상담")
        res = self.client.get(reverse("contact:inquiry") + "?kind=visit")
        self.assertContains(res, "출장·행사 상담 문의")

    def test_profile_photo_falls_back_to_bundled_image(self):
        res = self.client.get(reverse("core:about"))
        self.assertContains(res, "img/profile")
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, "img/profile")

    def test_prices_are_shown(self):
        res = self.client.get(reverse("consulting:list"))
        self.assertContains(res, "100,000")
        self.assertContains(res, "109")  # 위기 상담 안내

    def test_course_prices_are_hidden(self):
        for url in (reverse("academy:list"), reverse("academy:detail", args=["saju-basic"]), reverse("core:home")):
            with self.subTest(url=url):
                res = self.client.get(url)
                self.assertContains(res, "수강료 문의")
                for c in Course.objects.all():
                    self.assertNotContains(res, f"{c.price:,}원")
        res = self.client.get(reverse("academy:detail", args=["saju-basic"]))
        self.assertNotContains(res, '"priceCurrency"')

    def test_unpublished_course_is_hidden(self):
        Course.objects.filter(slug="saju-basic").update(is_published=False)
        res = self.client.get(reverse("academy:detail", args=["saju-basic"]))
        self.assertEqual(res.status_code, 404)

    def test_booking_placeholder_when_no_links(self):
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, "온라인 예약은 준비 중")
        self.assertNotContains(res, "네이버로 예약하기")

    def test_booking_buttons_appear_when_links_set(self):
        s = SiteSetting.load()
        s.naver_booking_url = "https://booking.naver.com/booking/13/bizes/1"
        s.kakao_channel_url = "https://pf.kakao.com/_abc/chat"
        s.save()
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, "https://booking.naver.com/booking/13/bizes/1")
        self.assertContains(res, "https://pf.kakao.com/_abc/chat")
        self.assertNotContains(res, "온라인 예약은 준비 중")

    def _valid_post(self, **extra):
        data = {
            "kind": "course",
            "course": Course.objects.get(slug="tarot-basic").pk,
            "name": "홍길동",
            "phone": "010-1234-5678",
            "contact_method": "kakao",
            "message": "다음 기수 개강일이 궁금해요.",
            "privacy_agreed": "on",
        }
        data.update(extra)
        return data

    def test_inquiry_is_saved(self):
        res = self.client.post(reverse("contact:inquiry"), self._valid_post())
        self.assertRedirects(res, reverse("contact:done"))
        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.course.slug, "tarot-basic")
        self.assertEqual(inquiry.status, Inquiry.Status.NEW)

    def test_inquiry_requires_consent(self):
        data = self._valid_post()
        del data["privacy_agreed"]
        res = self.client.post(reverse("contact:inquiry"), data)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_inquiry_rejects_bad_phone(self):
        res = self.client.post(reverse("contact:inquiry"), self._valid_post(phone="abc"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_spam_honeypot_is_dropped(self):
        res = self.client.post(reverse("contact:inquiry"), self._valid_post(website="spam.example"))
        self.assertRedirects(res, reverse("contact:done"))
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_course_link_prefills_form(self):
        res = self.client.get(reverse("contact:inquiry") + "?course=saju-basic")
        course = Course.objects.get(slug="saju-basic")
        self.assertContains(res, f'<option value="{course.pk}" selected>')

    def test_admin_pages_load(self):
        from django.contrib.auth.models import User

        User.objects.create_superuser("admin", "a@example.com", "pw-for-tests-only")
        self.client.login(username="admin", password="pw-for-tests-only")
        for name in ["core_sitesetting", "core_profile", "consulting_service", "academy_course", "contact_inquiry"]:
            with self.subTest(name=name):
                res = self.client.get(reverse(f"admin:{name}_changelist"), follow=True)
                self.assertEqual(res.status_code, 200)


class DeployTests(TestCase):
    def test_healthz_does_not_need_db(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as ctx:
            res = self.client.get("/healthz")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(ctx.captured_queries), 0)

    def test_if_empty_keeps_operator_deletions(self):
        call_command("load_sample_data", verbosity=0)
        Course.objects.filter(slug="tarot-oneday").delete()
        call_command("load_sample_data", "--if-empty", verbosity=0)
        self.assertFalse(Course.objects.filter(slug="tarot-oneday").exists())

    def test_ensure_admin(self):
        import os
        from unittest import mock

        from django.contrib.auth.models import User

        env = {"DJANGO_SUPERUSER_USERNAME": "owner", "DJANGO_SUPERUSER_PASSWORD": "long-enough-pw-1"}
        with mock.patch.dict(os.environ, env):
            call_command("ensure_admin", verbosity=0)
            call_command("ensure_admin", verbosity=0)  # 두 번 실행해도 안전
        self.assertTrue(User.objects.get(username="owner").is_superuser)
        with mock.patch.dict(os.environ, {**env, "DJANGO_SUPERUSER_PASSWORD": "new-password-2", "DJANGO_SUPERUSER_RESET_PASSWORD": "1"}):
            call_command("ensure_admin", verbosity=0)
        self.assertTrue(User.objects.get(username="owner").check_password("new-password-2"))
        with mock.patch.dict(os.environ, {"DJANGO_SUPERUSER_USERNAME": "x", "DJANGO_SUPERUSER_PASSWORD": "short"}):
            call_command("ensure_admin", verbosity=0)
        self.assertFalse(User.objects.filter(username="x").exists())
