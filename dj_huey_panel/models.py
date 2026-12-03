from django.db import models


class HueyPanelPlaceholder(models.Model):
    """Navigation entry only; no database table is used by this model."""

    class Meta:
        managed = False
        verbose_name = "DJ Huey Panel"
        verbose_name_plural = "DJ Huey Panel"
        permissions = [("view_panel", "Can view Huey panel")]
