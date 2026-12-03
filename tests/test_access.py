from unittest.mock import patch

import pytest
from django.contrib.auth.models import Permission
from django.urls import reverse

pytestmark = pytest.mark.django_db

ENDPOINTS = [
    ("dj_huey_panel:index", {}),
    ("dj_huey_panel:tasks", {}),
    ("dj_huey_panel:queues", {}),
    ("dj_huey_panel:queue_detail", {"queue_name": "emails"}),
    ("dj_huey_panel:task_detail", {"task_id": "unknown"}),
    ("dj_huey_panel:periodic_tasks", {}),
    ("dj_huey_panel:workers", {}),
    ("dj_huey_panel:configuration", {}),
    ("admin:dj_huey_panel_hueypanelplaceholder_changelist", {}),
]


@pytest.mark.parametrize("name,kwargs", ENDPOINTS)
def test_configured_permission_guards_every_endpoint(staff_client, django_user_model, settings, name, kwargs):
    settings.DJ_HUEY_PANEL_SETTINGS = {
        **settings.DJ_HUEY_PANEL_SETTINGS,
        "VIEW_PERMISSION": "dj_huey_panel.view_panel",
    }
    url = reverse(name, kwargs=kwargs)
    with patch("dj_huey_panel.views.get_backend") as backend:
        assert staff_client.get(url).status_code == 403
        backend.assert_not_called()
    user = django_user_model.objects.get(username="staff")
    user.user_permissions.add(Permission.objects.get(content_type__app_label="dj_huey_panel", codename="view_panel"))
    expected = 302 if name.startswith("admin:") else 200
    assert staff_client.get(url).status_code == expected


def test_admin_navigation_respects_configured_permission(staff_client, django_user_model, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"VIEW_PERMISSION": "dj_huey_panel.view_panel"}
    assert b"DJ Huey Panel" not in staff_client.get(reverse("admin:index")).content
    user = django_user_model.objects.get(username="staff")
    user.user_permissions.add(Permission.objects.get(content_type__app_label="dj_huey_panel", codename="view_panel"))
    assert b"DJ Huey Panel" in staff_client.get(reverse("admin:index")).content


def test_permission_never_grants_access_to_nonstaff(client, django_user_model, settings):
    settings.DJ_HUEY_PANEL_SETTINGS = {"VIEW_PERMISSION": "dj_huey_panel.view_panel"}
    user = django_user_model.objects.create_user("not-staff")
    user.user_permissions.add(Permission.objects.get(content_type__app_label="dj_huey_panel", codename="view_panel"))
    client.force_login(user)
    assert client.get(reverse("dj_huey_panel:index")).status_code == 302
