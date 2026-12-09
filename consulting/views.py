from django.shortcuts import render

from content.models import Review

from .models import Service


def service_list(request):
    services = Service.objects.published()
    groups = []
    for value, label in Service.Category.choices:
        items = [s for s in services if s.category == value]
        if items:
            groups.append({"key": value, "label": label, "items": items})
    reviews = Review.objects.published().filter(kind=Review.Kind.CONSULTING).select_related("service")[:3]
    return render(request, "consulting/service_list.html", {"groups": groups, "reviews": reviews})
