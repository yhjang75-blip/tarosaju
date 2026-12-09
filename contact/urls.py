from django.urls import path

from . import views

app_name = "contact"

urlpatterns = [
    path("", views.inquiry, name="inquiry"),
    path("done/", views.done, name="done"),
]
