from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel
from apps.questions.models import Question
from apps.resources.models import PreviousPaper, VideoLecture


class Bookmark(TimeStampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, null=True, blank=True, related_name='bookmarked_by')
    paper = models.ForeignKey(PreviousPaper, on_delete=models.CASCADE, null=True, blank=True, related_name='bookmarked_by')
    video = models.ForeignKey(VideoLecture, on_delete=models.CASCADE, null=True, blank=True, related_name='bookmarked_by')
    list_name_gu = models.CharField(max_length=100, default='મારી રિવિઝન યાદી')
    video_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=100, db_index=True)
    target_model = models.CharField(max_length=80)
    target_id = models.CharField(max_length=50, blank=True)
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
