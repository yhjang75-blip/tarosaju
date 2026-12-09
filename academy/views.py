from django.shortcuts import get_object_or_404, render

from content.models import Review

from .models import Course


def course_list(request):
    return render(request, "academy/course_list.html", {"courses": Course.objects.published()})


def course_detail(request, slug):
    course = get_object_or_404(Course.objects.published(), slug=slug)
    reviews = Review.objects.published().filter(course=course)[:4]
    return render(request, "academy/course_detail.html", {"course": course, "reviews": reviews})
