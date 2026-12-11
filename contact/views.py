from django.conf import settings
from django.shortcuts import redirect, render

from academy.models import Course
from consulting.models import Service

from .forms import InquiryForm
from .models import Inquiry
from .notify import notify_new_inquiry


def inquiry(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            if not form.is_spam():
                inquiry = form.save()
                notify_new_inquiry(inquiry, request)
            return redirect("contact:done")
    else:
        initial = {}
        kind = request.GET.get("kind")
        if kind in Inquiry.Kind.values:
            initial["kind"] = kind
        service_id = request.GET.get("service")
        if service_id and service_id.isdigit():
            service = Service.objects.published().filter(pk=service_id).first()
            if service:
                initial.update(kind=Inquiry.Kind.CONSULTING, service=service)
        course_slug = request.GET.get("course")
        if course_slug:
            course = Course.objects.published().filter(slug=course_slug).first()
            if course:
                initial.update(kind=Inquiry.Kind.COURSE, course=course)
        form = InquiryForm(initial=initial)
    return render(
        request,
        "contact/inquiry.html",
        {"form": form, "retention_days": settings.INQUIRY_RETENTION_DAYS},
    )


def done(request):
    return render(request, "contact/done.html")
