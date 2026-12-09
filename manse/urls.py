from django.urls import path

from . import views

app_name = "manse"

urlpatterns = [
    path("", views.manse, name="manse"),
    path("convert/", views.convert, name="convert"),
]
