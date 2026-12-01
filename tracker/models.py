from django.conf import settings
from django.db import models

from jobs.models import Job


class SavedJob(models.Model):
    """A job one user saved to their tracker, with where they are in applying for it."""

    class Status(models.TextChoices):
        SAVED = "saved", "Saved"
        APPLIED = "applied", "Applied"
        INTERVIEWING = "interviewing", "Interviewing"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_jobs")
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="saved_by")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SAVED)
    saved_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-saved_at", "-id"]  # most recently saved first
        constraints = [
            # Saving the same job twice never creates a second row.
            models.UniqueConstraint(fields=["user", "job"], name="unique_saved_job_per_user"),
        ]

    def __str__(self):
        return f"{self.user} · {self.job} ({self.get_status_display()})"
