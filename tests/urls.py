from django.contrib import admin
from django.urls import include, path

urlpatterns = [path("panel/", include("dj_huey_panel.urls")), path("admin/", admin.site.urls)]
