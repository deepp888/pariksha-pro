from django.db import models
from apps.core.models import TimeStampedModel
from apps.exams.models import Examination, Subject, Topic


class PreviousPaper(TimeStampedModel):
    class PaperType(models.TextChoices):
        PRELIMS = 'prelims', 'પ્રિલિમ્સ (Prelims)'
        MAINS = 'mains', 'મુખ્ય પરીક્ષા (Mains)'
        WRITTEN = 'written', 'લેખિત પરીક્ષા'
        MODEL = 'model', 'ડેમો / મોડેલ પેપર'

    examination = models.ForeignKey(Examination, on_delete=models.PROTECT, related_name='previous_papers')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='previous_papers')
    title_gu = models.CharField(max_length=255)
    exam_year = models.PositiveIntegerField(db_index=True)
    exam_date = models.DateField(null=True, blank=True)
    paper_type = models.CharField(max_length=20, choices=PaperType.choices, default=PaperType.WRITTEN)
    language = models.CharField(max_length=30, default='ગુજરાતી')

    pdf_file = models.FileField(upload_to='papers/', blank=True, null=True)
    external_pdf_url = models.URLField(blank=True)
    official_source_url = models.URLField(blank=True)
    allow_download = models.BooleanField(default=True)

    is_official_verified = models.BooleanField(default=False, db_index=True)
    verification_notes = models.TextField(blank=True)
    is_published = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-exam_year', '-created_at']


class AnswerKey(TimeStampedModel):
    class KeyType(models.TextChoices):
        PROVISIONAL = 'provisional', 'પ્રોવિઝનલ આન્સર કી'
        FINAL = 'final', 'ફાઇનલ આન્સર કી'

    paper = models.ForeignKey(PreviousPaper, on_delete=models.CASCADE, related_name='answer_keys')
    key_type = models.CharField(max_length=20, choices=KeyType.choices, default=KeyType.FINAL)
    pdf_file = models.FileField(upload_to='answer_keys/', blank=True, null=True)
    official_url = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False)


class VideoLecture(TimeStampedModel):
    title_gu = models.CharField(max_length=255)
    youtube_url = models.URLField()
    youtube_video_id = models.CharField(max_length=20, db_index=True)
    thumbnail_url = models.URLField(blank=True)
    channel_name = models.CharField(max_length=150)

    examinations = models.ManyToManyField(Examination, related_name='videos', blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name='videos')
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True, related_name='videos')
    language = models.CharField(max_length=30, default='ગુજરાતી')
    description_gu = models.TextField(blank=True)

    embed_allowed = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-created_at']


class StudyMaterial(TimeStampedModel):
    class Category(models.TextChoices):
        NOTES = 'notes', 'વિષયવાર નોટ્સ'
        SYLLABUS = 'syllabus', 'પરીક્ષા અભ્યાસક્રમ'
        IMPORTANT = 'important', 'મહત્વના ટોપિક્સ'
        FORMULAS = 'formulas', 'સૂત્રોની શીટ (Formula Sheet)'
        REVISION = 'revision', 'રિવિઝન નોટ્સ'
        CURRENT_AFFAIRS = 'current_affairs', 'વર્તમાન પ્રવાહો'
        NOTIFICATION = 'notification', 'અધિકૃત સૂચના'

    title_gu = models.CharField(max_length=255)
    category = models.CharField(max_length=25, choices=Category.choices, db_index=True)
    examinations = models.ManyToManyField(Examination, related_name='study_materials', blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='study_materials')
    description_gu = models.TextField(blank=True)

    pdf_file = models.FileField(upload_to='study_materials/', blank=True, null=True)
    external_url = models.URLField(blank=True)
    source_name = models.CharField(max_length=150, blank=True)
    published_date = models.DateField(null=True, blank=True)
    allow_download = models.BooleanField(default=True)
    is_published = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-published_date', '-created_at']


class CurrentAffairsNote(models.Model):
    class Category(models.TextChoices):
        GUJARAT = 'gujarat', 'ગુજરાત'
        NATIONAL = 'national', 'ભારત'
        POLITY_LAW = 'polity_law', 'બંધારણ / કાયદો'
        SCIENCE_TECH = 'science_tech', 'વિજ્ઞાન અને ટેકનોલોજી'

    title_gu = models.CharField(max_length=220)
    summary_gu = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.GUJARAT)
    event_date = models.DateField(db_index=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-event_date', '-id']

    def __str__(self):
        return f'{self.event_date} - {self.title_gu[:50]}'
