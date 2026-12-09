from django.urls import path

from . import views

app_name = "content"

urlpatterns = [
    path("reviews/", views.reviews, name="reviews"),
    path("reviews/write/", views.review_write, name="review_write"),
    path("reviews/done/", views.review_done, name="review_done"),
    path("columns/", views.articles, name="articles"),
    path("columns/<int:pk>/", views.article, name="article"),
    path("faq/", views.faq, name="faq"),
]
