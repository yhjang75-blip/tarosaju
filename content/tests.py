import json
import re

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from academy.models import Course
from core.models import SiteSetting

from .models import Article, Faq, Review
from .templatetags.content_tags import article_body


class Seeded(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_sample_data", verbosity=0)


class ReviewTests(Seeded):
    def test_no_fake_reviews_are_seeded(self):
        self.assertEqual(Review.objects.count(), 0)
        self.assertContains(self.client.get(reverse("content:reviews")), "아직 공개된 후기가 없어요")

    def test_submitted_review_waits_for_approval(self):
        res = self.client.post(reverse("content:review_write"), {
            "kind": "course", "course": Course.objects.get(slug="tarot-basic").pk, "name": "홍길동",
            "rating": "5", "text": "카드 의미를 쉽게 알려 주셔서 좋았어요.", "agreed_to_publish": "on",
        })
        self.assertRedirects(res, reverse("content:review_done"))
        r = Review.objects.get()
        self.assertFalse(r.is_published)
        self.assertNotContains(self.client.get(reverse("content:reviews")), "카드 의미를")

        r.is_published = True
        r.save()
        res = self.client.get(reverse("content:reviews"))
        self.assertContains(res, "카드 의미를")
        self.assertContains(res, "홍**")
        self.assertNotContains(res, "홍길동")
        self.assertContains(self.client.get(reverse("academy:detail", args=["tarot-basic"])), "수강 후기")
        self.assertContains(self.client.get(reverse("core:home")), "다녀가신 분들의 이야기")

    def test_review_requires_consent_and_length(self):
        self.client.post(reverse("content:review_write"), {"kind": "consulting", "name": "a", "rating": "5", "text": "짧음"})
        self.assertEqual(Review.objects.count(), 0)

    def test_honeypot(self):
        self.client.post(reverse("content:review_write"), {
            "kind": "consulting", "name": "봇", "rating": "5", "text": "광고 광고 광고 광고 광고",
            "agreed_to_publish": "on", "website": "spam",
        })
        self.assertEqual(Review.objects.count(), 0)

    def test_masked_name(self):
        self.assertEqual(Review(name="김").masked_name, "김*")
        self.assertEqual(Review(name="남궁민수").masked_name, "남***")


class ArticleTests(Seeded):
    def test_list_and_detail(self):
        a = Article.objects.first()
        self.assertContains(self.client.get(reverse("content:articles")), a.title)
        res = self.client.get(a.get_absolute_url())
        self.assertContains(res, "<h2>", html=False)
        self.assertContains(res, '"@type": "Article"', html=False)
        self.assertContains(res, f'<meta property="og:title" content="{a.title}">', html=False)

    def test_unpublished_hidden(self):
        a = Article.objects.first()
        a.is_published = False
        a.save()
        self.assertEqual(self.client.get(a.get_absolute_url()).status_code, 404)

    def test_body_markup_is_escaped(self):
        html = article_body("## 제목\n\n<script>alert(1)</script>\n둘째 줄")
        self.assertIn("<h2>제목</h2>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("<br>", html)


class FaqTests(Seeded):
    def test_only_published_faqs_with_jsonld(self):
        res = self.client.get(reverse("content:faq"))
        self.assertContains(res, "태어난 시간을 모르는데")
        self.assertNotContains(res, "환불은 어떻게")  # 운영자가 작성할 때까지 비공개
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', res.content.decode(), re.S)
        data = json.loads(m.group(1))
        self.assertEqual(data["@type"], "FAQPage")
        self.assertEqual(len(data["mainEntity"]), Faq.objects.published().count())


class SeoTests(Seeded):
    def test_sitemap_and_robots(self):
        res = self.client.get("/sitemap.xml")
        self.assertEqual(res.status_code, 200)
        body = res.content.decode()
        for path in ["/manse/", "/dream/", "/courses/saju-basic/", Article.objects.first().get_absolute_url()]:
            self.assertIn(path, body)
        robots = self.client.get("/robots.txt").content.decode()
        self.assertIn("Disallow: /admin/", robots)
        self.assertIn("/sitemap.xml", robots)

    def test_head_tags(self):
        s = SiteSetting.load()
        s.naver_verification = "naver123"
        s.google_verification = "google456"
        s.save()
        res = self.client.get(reverse("core:home"))
        self.assertContains(res, '<link rel="canonical" href="http://testserver/">', html=False)
        self.assertContains(res, 'content="naver123"')
        self.assertContains(res, 'content="google456"')
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', res.content.decode(), re.S)
        self.assertEqual(json.loads(m.group(1))["@type"], "LocalBusiness")

    def test_course_jsonld_is_valid(self):
        res = self.client.get(reverse("academy:detail", args=["saju-basic"]))
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', res.content.decode(), re.S)
        data = json.loads(m.group(1))
        self.assertEqual(data["@type"], "Course")
        self.assertNotIn("offers", data)  # 수강료는 공개하지 않고 문의로 안내한다
