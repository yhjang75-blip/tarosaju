from django.urls import path

from . import views

app_name = "consulting"

urlpatterns = [
    path("", views.service_list, name="list"),
]
