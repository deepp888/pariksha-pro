from django.db import models
from apps.core.models import TimeStampedModel


class Examination(TimeStampedModel):
    name_gu = models.CharField(max_length=200, unique=True)
    name_en = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    conducting_body = models.CharField(max_length=150, blank=True)
    description_gu = models.TextField()
    official_syllabus_gu = models.TextField(blank=True)
    official_website = models.URLField(blank=True)
    icon_class = models.CharField(max_length=80, default='bi-mortarboard')
    is_popular = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name_gu']

    def __str__(self):
        return self.name_gu


class ExamPattern(TimeStampedModel):
    examination = models.ForeignKey(Examination, on_delete=models.CASCADE, related_name='patterns')
    stage_name_gu = models.CharField(max_length=120, default="મુખ્ય લેખિત પરીક્ષા")
    total_questions = models.PositiveIntegerField()
    total_marks = models.DecimalField(max_digits=6, decimal_places=2)
    marks_per_question = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    negative_marking_enabled = models.BooleanField(default=True)
    negative_marks_per_wrong = models.DecimalField(max_digits=5, decimal_places=3, default=0.250)
    unattempted_penalty = models.DecimalField(max_digits=5, decimal_places=3, default=0.000)
    duration_minutes = models.PositiveIntegerField()
    passing_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=40.00)
    pattern_notes_gu = models.TextField(blank=True)
    is_current = models.BooleanField(default=True, db_index=True)
    effective_from = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-is_current', '-effective_from']

    def __str__(self):
        return f"{self.examination.name_gu} — {self.stage_name_gu}"


class Subject(TimeStampedModel):
    name_gu = models.CharField(max_length=150, unique=True)
    name_en = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    description_gu = models.TextField(blank=True)
    examinations = models.ManyToManyField(Examination, related_name='subjects', blank=True)
    icon_class = models.CharField(max_length=80, default='bi-book')
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', 'name_gu']

    def __str__(self):
        return self.name_gu


class Topic(TimeStampedModel):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    name_gu = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200)
    description_gu = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['display_order', 'name_gu']
        constraints = [
            models.UniqueConstraint(fields=['subject', 'slug'], name='unique_topic_per_subject')
        ]

    def __str__(self):
        return f"{self.subject.name_gu} > {self.name_gu}"


class Notification(TimeStampedModel):
    class Category(models.TextChoices):
        EXAM_DATE = 'exam_date', 'પરીક્ષા તારીખ'
        RECRUITMENT = 'recruitment', 'ભરતી જાહેરાત'
        RESULT = 'result', 'પરિણામ'
        SYLLABUS = 'syllabus', 'અભ્યાસક્રમ અપડેટ'
        GENERAL = 'general', 'સામાન્ય સૂચના'

    title_gu = models.CharField(max_length=255)
    summary_gu = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.GENERAL)
    examination = models.ForeignKey(Examination, on_delete=models.SET_NULL, null=True, blank=True, related_name='notifications')
    official_source_url = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=False, db_index=True)
    published_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-published_date', '-created_at']

    def __str__(self):
        return self.title_gu
