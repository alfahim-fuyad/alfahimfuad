"""Log records for manually triggered database updates.

The /dashboard/database/ page lets the owner run ``python manage.py
migrate`` by hand — migrations are NOT executed automatically on
deploy, to keep regular releases from touching the Neon database.
Every run stores its timestamp and output here, so the owner can see
what was applied and when.
"""
from django.db import models


class DBUpdateLog(models.Model):
    """One manual "Update database" run from the dashboard."""

    ran_at = models.DateTimeField(auto_now_add=True)
    applied_count = models.PositiveIntegerField(default=0)
    success = models.BooleanField(default=True)
    output = models.TextField(blank=True)

    class Meta:
        ordering = ["-ran_at"]
        verbose_name = "database update log"
        verbose_name_plural = "database update logs"

    def __str__(self):
        return f"DB update {self.ran_at:%d %b %Y, %H:%M} ({self.applied_count} applied)"
