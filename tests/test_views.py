import pytest
from django.urls import reverse

from dj_huey_panel.queues import get_queue

pytestmark = pytest.mark.django_db

PAGES = ["index", "tasks", "queues", "periodic_tasks", "workers", "configuration"]


@pytest.mark.parametrize("page", PAGES)
def test_staff_pages_render(staff_client, page):
    response = staff_client.get(reverse(f"dj_huey_panel:{page}"), {"queue": "emails"})
    assert response.status_code == 200
    assert response.context["queue_name"] == "emails"
    assert b"DJ Huey Panel" in response.content
    assert response.content.count(b'aria-current="page"') == 1


@pytest.mark.parametrize("page", PAGES + ["task_detail", "queue_detail"])
def test_all_pages_require_active_staff(client, django_user_model, page):
    kwargs = (
        {"task_id": "unknown"}
        if page == "task_detail"
        else ({"queue_name": "emails"} if page == "queue_detail" else {})
    )
    url = reverse(f"dj_huey_panel:{page}", kwargs=kwargs)
    assert client.get(url).status_code == 302
    user = django_user_model.objects.create_user("regular")
    client.force_login(user)
    assert client.get(url).status_code == 302
    user.is_staff = True
    user.is_active = False
    user.save()
    client.force_login(user)
    assert client.get(url).status_code == 302


def test_unknown_queues_and_disabled_history_are_rejected(staff_client, settings):
    assert staff_client.get(reverse("dj_huey_panel:index"), {"queue": "missing"}).status_code == 404
    assert staff_client.get(reverse("dj_huey_panel:queue_detail", args=["missing"])).status_code == 404
    settings.DJ_HUEY_PANEL_SETTINGS = {"TRACK_TASKS": False}
    assert staff_client.get(reverse("dj_huey_panel:tasks"), {"source": "history"}).status_code == 404


def test_task_links_preserve_queue_and_escape_payloads(staff_client):
    huey = get_queue("emails")

    @huey.task()
    def echo(value):
        return value

    result = echo("<script>alert(1)</script>")
    response = staff_client.get(reverse("dj_huey_panel:tasks"), {"queue": "emails"})
    assert f"{result.id}/?queue=emails" in response.content.decode()
    response = staff_client.get(reverse("dj_huey_panel:task_detail", args=[result.id]), {"queue": "emails"})
    assert response.status_code == 200
    assert b"&lt;script&gt;" in response.content
    assert b"<script>alert(1)</script>" not in response.content
    response = staff_client.get(reverse("dj_huey_panel:task_detail", args=[result.id]))
    assert response.context["task"] is None


def test_consumers_do_not_claim_live_status(staff_client):
    response = staff_client.get(reverse("dj_huey_panel:workers"))
    assert b"Live consumer status is unavailable" in response.content


def test_admin_navigation(staff_client):
    response = staff_client.get(reverse("admin:index"))
    assert b"DJ Huey Panel" in response.content
    response = staff_client.get(reverse("admin:dj_huey_panel_hueypanelplaceholder_changelist"))
    assert response.status_code == 302
    assert response.url == reverse("dj_huey_panel:index")
