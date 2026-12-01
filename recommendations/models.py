from django.conf import settings
from django.db import models


class RecommendationSet(models.Model):
    """The AI's latest picks for one user, saved so "For you" opens instantly (like a feed).

    `fingerprint` summarises exactly what the AI was shown (profile, jobs, model). When it no longer matches,
    the picks are out of date and the page fetches fresh ones in the background.
    """

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recommendation_set")
    fingerprint = models.CharField(max_length=64)
    updated_at = models.DateTimeField(auto_now=True)  # when the AI made these picks

    def __str__(self):
        return f"Recommendations for {self.user}"


class SavedRecommendation(models.Model):
    """One saved pick: a job and the AI's one-sentence reason, in the AI's order (best fit first)."""

    recommendation_set = models.ForeignKey(RecommendationSet, on_delete=models.CASCADE, related_name="items")
    job = models.ForeignKey("jobs.Job", on_delete=models.CASCADE, related_name="+")
    reason = models.TextField()
    rank = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["rank"]
