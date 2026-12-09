from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from academy.models import Course

from .models import Article


class StaticSitemap(Sitemap):
    changefreq = "weekly"

    def items(self):
        return [
            ("core:home", 1.0), ("core:about", 0.6), ("consulting:list", 0.9), ("academy:list", 0.9),
            ("manse:manse", 0.9), ("manse:convert", 0.5), ("fortune:today", 0.8), ("fortune:dream", 0.8),
            ("fortune:numerology", 0.8),
            ("content:reviews", 0.6), ("content:articles", 0.7), ("content:faq", 0.6), ("contact:inquiry", 0.5),
        ]

    def location(self, item):
        return reverse(item[0])

    def priority(self, item):
        return item[1]


class CourseSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Course.objects.published()


class ArticleSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return Article.objects.published()

    def lastmod(self, obj):
        return obj.published_at


SITEMAPS = {"static": StaticSitemap, "courses": CourseSitemap, "articles": ArticleSitemap}
