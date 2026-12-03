from django.apps import AppConfig


class HueyPanelHistoryConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "dj_huey_panel.history"
    label = "dj_huey_panel_history"
    verbose_name = "Huey execution history"
