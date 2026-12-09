from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ReviewForm
from .models import Article, Faq, Review


def reviews(request):
    kind = request.GET.get("kind") or ""
    qs = Review.objects.published().select_related("service", "course")
    if kind in Review.Kind.values:
        qs = qs.filter(kind=kind)
    else:
        kind = ""
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "content/reviews.html", {"page": page, "kind": kind, "kinds": Review.Kind.choices})


def review_write(request):
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            if not form.is_spam():
                review = form.save(commit=False)
                review.is_published = False  # 운영자 승인 후 공개
                review.save()
            return redirect("content:review_done")
    else:
        form = ReviewForm(initial={"kind": request.GET.get("kind", "consulting")})
    return render(request, "content/review_write.html", {"form": form})


def review_done(request):
    return render(request, "content/review_done.html")


def articles(request):
    category = request.GET.get("category") or ""
    qs = Article.objects.published()
    if category in Article.Category.values:
        qs = qs.filter(category=category)
    else:
        category = ""
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    return render(request, "content/articles.html",
                  {"page": page, "category": category, "categories": Article.Category.choices})


def article(request, pk):
    obj = get_object_or_404(Article.objects.published(), pk=pk)
    related = Article.objects.published().filter(category=obj.category).exclude(pk=obj.pk)[:3]
    return render(request, "content/article.html", {"article": obj, "related": related})


def faq(request):
    groups = []
    items = list(Faq.objects.published())
    for value, label in Faq.Category.choices:
        qs = [f for f in items if f.category == value]
        if qs:
            groups.append({"label": label, "items": qs})
    return render(request, "content/faq.html", {"groups": groups, "all_faqs": items})


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /contact/done/",
        "Disallow: /reviews/done/",
        "Allow: /",
        "",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")
