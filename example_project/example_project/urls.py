from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/dj-huey-panel/", include("dj_huey_panel.urls")),
    path("admin/", admin.site.urls),
    path("tasks/", include("app.urls")),
]
