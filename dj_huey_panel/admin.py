from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseRedirect
from django.urls import reverse

from .access import has_panel_access
from .models import HueyPanelPlaceholder


@admin.register(HueyPanelPlaceholder)
class HueyPanelPlaceholderAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return has_panel_access(request.user)

    def changelist_view(self, request, extra_context=None):
        if not has_panel_access(request.user):
            raise PermissionDenied
        return HttpResponseRedirect(reverse("dj_huey_panel:index"))

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return has_panel_access(request.user)
