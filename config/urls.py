from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path

from content.sitemaps import SITEMAPS
from content.views import robots_txt

admin.site.site_header = "사이트 관리"
admin.site.site_title = "사이트 관리"
admin.site.index_title = "무엇을 관리할까요?"

def healthz(request):
    """서버가 살아 있는지 확인하는 주소. DB를 건드리지 않아 Neon이 쉴 수 있다."""
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("healthz", healthz, name="healthz"),
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots"),
    path("services/", include("consulting.urls")),
    path("courses/", include("academy.urls")),
    path("contact/", include("contact.urls")),
    path("manse/", include("manse.urls")),
    path("", include("fortune.urls")),
    path("", include("content.urls")),
    path("", include("core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
