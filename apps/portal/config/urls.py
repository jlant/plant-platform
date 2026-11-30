from django.contrib import admin
from django.urls import include, path

from .views import healthz

admin.site.site_header = "Plant Platform"
admin.site.site_title = "Plant Platform admin"
admin.site.index_title = "Administration"

urlpatterns = [
    path("", include("portal.downtime.urls")),
    path("admin/", admin.site.urls),
    path("healthz/", healthz, name="healthz"),
]
