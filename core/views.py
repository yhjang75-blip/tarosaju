from django.conf import settings
from django.shortcuts import render

from academy.models import Course
from consulting.models import Service
from content.models import Article, Review

from .models import Profile


def home(request):
    return render(
        request,
        "core/home.html",
        {
            "profile": Profile.load(),
            "featured_services": Service.objects.published().filter(is_featured=True)[:4],
            "courses": Course.objects.published()[:3],
            "reviews": Review.objects.published().filter(is_featured=True)[:3]
            or Review.objects.published()[:3],
            "articles": Article.objects.published()[:3],
        },
    )


def about(request):
    return render(request, "core/about.html", {"profile": Profile.load()})


def privacy(request):
    return render(
        request,
        "core/privacy.html",
        {"retention_days": settings.INQUIRY_RETENTION_DAYS},
    )
