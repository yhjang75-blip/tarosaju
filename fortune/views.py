from django.shortcuts import render
from django.views.decorators.cache import never_cache

from .forms import FortuneForm
from .logic import daily_fortune, normalize, search_dreams
from .models import DreamEntry
from .numerology import reading


@never_cache
def today(request):
    result = None
    if request.method == "POST":
        form = FortuneForm(request.POST)
        if form.is_valid():
            # 생년월일은 저장하지 않고 이 응답에서만 쓴다.
            result = daily_fortune(form.cleaned_data["birth"])
    else:
        form = FortuneForm()
    return render(request, "fortune/today.html", {"form": form, "f": result})


def dream(request):
    q = (request.GET.get("q") or "").strip()[:60]
    category = request.GET.get("category") or ""
    if category not in DreamEntry.Category.values:
        category = ""
    searched = bool(normalize(q) or category)
    results = search_dreams(q, category or None, limit=60 if category and not q else 20) if searched else []
    popular = [] if searched else DreamEntry.objects.filter(is_published=True, is_popular=True).order_by("keyword")
    return render(request, "fortune/dream.html", {
        "q": q,
        "category": category,
        "categories": DreamEntry.Category.choices,
        "results": results,
        "searched": searched,
        "popular": popular,
        "total": DreamEntry.objects.filter(is_published=True).count(),
    })


@never_cache
def numerology(request):
    result = None
    if request.method == "POST":
        form = FortuneForm(request.POST)
        if form.is_valid():
            # 생년월일은 저장하지 않고 이 응답에서만 쓴다.
            result = reading(form.cleaned_data["birth"])
    else:
        form = FortuneForm()
    return render(request, "fortune/numerology.html", {"form": form, "n": result})
