from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class LeaderboardEntry(models.Model):
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=80, default="Gujarat")
    score = models.FloatField(default=0)
    total_marks = models.PositiveIntegerField(default=200)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-score", "name"]
        verbose_name = "Leaderboard Topper"
        verbose_name_plural = "Leaderboard Toppers"

    def __str__(self):
        return f"{self.name} ({self.score}/{self.total_marks})"
