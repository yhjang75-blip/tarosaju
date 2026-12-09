from django.urls import path

from . import views

app_name = "fortune"

urlpatterns = [
    path("fortune/", views.today, name="today"),
    path("dream/", views.dream, name="dream"),
    path("numerology/", views.numerology, name="numerology"),
]
