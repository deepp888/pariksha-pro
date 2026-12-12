from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel
from apps.exams.models import Examination, Subject, Topic


class Question(TimeStampedModel):
    class Difficulty(models.TextChoices):
        EASY = 'easy', 'સરળ'
        MEDIUM = 'medium', 'મધ્યમ'
        HARD = 'hard', 'મુશ્કેલ'

    class SourceCategory(models.TextChoices):
        PYQ = 'pyq', 'જૂના પરીક્ષાના પ્રશ્નો (PYQ)'
        ORIGINAL = 'original', 'મૂળ પ્રેક્ટિસ પ્રશ્નો (Original Practice)'
        EXPERT = 'expert', 'નિષ્ણાત દ્વારા ચકાસાયેલ (Expert-Reviewed)'

    class VerificationStatus(models.TextChoices):
        DRAFT = 'draft', 'ડ્રાફ્ટ (Unpublished)'
        PENDING = 'pending', 'ચકાસણી બાકી'
        VERIFIED = 'verified', 'ચકાસાયેલ (Verified)'
        DISPUTED = 'disputed', 'વિવાદિત / સુધારણા જરૂરી'

    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name='questions')
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True, related_name='questions')
    examinations = models.ManyToManyField(Examination, related_name='questions', blank=True)

    question_text_gu = models.TextField()
    explanation_gu = models.TextField()
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.MEDIUM, db_index=True)

    source_category = models.CharField(max_length=20, choices=SourceCategory.choices, default=SourceCategory.ORIGINAL, db_index=True)
    original_exam_name = models.CharField(max_length=200, blank=True)
    exam_year = models.PositiveIntegerField(null=True, blank=True, db_index=True)
    source_reference_url = models.URLField(blank=True)
    is_demo_content = models.BooleanField(default=False, db_index=True)

    verification_status = models.CharField(max_length=20, choices=VerificationStatus.choices, default=VerificationStatus.DRAFT, db_index=True)
    is_published = models.BooleanField(default=False, db_index=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_questions')
    version = models.PositiveIntegerField(default=1)

    class Meta:
        indexes = [
            models.Index(fields=['subject', 'difficulty', 'is_published']),
            models.Index(fields=['source_category', 'verification_status']),
        ]

    def __str__(self):
        return f"[{self.subject.name_gu}] {self.question_text_gu[:65]}"


class QuestionOption(models.Model):
    class Label(models.TextChoices):
        A = 'A', 'વિકલ્પ A'
        B = 'B', 'વિકલ્પ B'
        C = 'C', 'વિકલ્પ C'
        D = 'D', 'વિકલ્પ D'

    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    label = models.CharField(max_length=1, choices=Label.choices)
    option_text_gu = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ['label']
        constraints = [
            models.UniqueConstraint(fields=['question', 'label'], name='unique_option_label_per_question')
        ]

    def __str__(self):
        return f"{self.label}: {self.option_text_gu[:40]}"


class ContentVerification(TimeStampedModel):
    class ContentType(models.TextChoices):
        QUESTION = 'question', 'પ્રશ્ન'
        PAPER = 'paper', 'જૂનું પ્રશ્નપત્ર'
        VIDEO = 'video', 'વિડિયો લેકચર'
        MATERIAL = 'material', 'અભ્યાસ સામગ્રી'

    class Action(models.TextChoices):
        APPROVED = 'approved', 'મંજૂર (Verified)'
        REJECTED = 'rejected', 'નામંજૂર'
        FLAGGED = 'flagged', 'સુધારણા માટે ફ્લેગ'

    content_type = models.CharField(max_length=20, choices=ContentType.choices, db_index=True)
    object_id = models.PositiveIntegerField()
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=Action.choices)
    remarks = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['content_type', 'object_id'])]
