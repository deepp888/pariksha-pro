from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel
from apps.exams.models import Examination, ExamPattern, Subject, Topic
from apps.questions.models import Question, QuestionOption


class MockTest(TimeStampedModel):
    class TestType(models.TextChoices):
        FULL_LENGTH = 'full', 'સંપૂર્ણ પરીક્ષા (Full-Length)'
        SUBJECT_WISE = 'subject', 'વિષયવાર ટેસ્ટ'
        TOPIC_WISE = 'topic', 'ટોપિકવાર પ્રેક્ટિસ'
        DAILY = 'daily', 'દૈનિક પ્રેક્ટિસ ચેલેન્જ'

    title_gu = models.CharField(max_length=255)
    slug = models.SlugField(max_length=270, unique=True)
    test_type = models.CharField(max_length=20, choices=TestType.choices, default=TestType.FULL_LENGTH, db_index=True)
    examination = models.ForeignKey(Examination, on_delete=models.SET_NULL, null=True, blank=True, related_name='mock_tests')
    exam_pattern = models.ForeignKey(ExamPattern, on_delete=models.SET_NULL, null=True, blank=True, related_name='mock_tests')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='mock_tests')
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True, related_name='mock_tests')

    instructions_gu = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=60)
    marks_per_question = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    negative_marking_enabled = models.BooleanField(default=True)
    negative_marks_per_wrong = models.DecimalField(max_digits=5, decimal_places=3, default=0.250)

    is_published = models.BooleanField(default=False, db_index=True)
    is_demo_content = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title_gu


class MockTestQuestion(models.Model):
    mock_test = models.ForeignKey(MockTest, on_delete=models.CASCADE, related_name='test_questions')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='in_mock_tests')
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(fields=['mock_test', 'question'], name='unique_question_per_mock_test')
        ]


class TestAttempt(TimeStampedModel):
    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', 'ચાલુ છે'
        SUBMITTED = 'submitted', 'સબમિટ થયેલ'
        AUTO_SUBMITTED = 'auto_submitted', 'સમય પૂર્ણ (Auto-Submitted)'

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='test_attempts', null=True, blank=True)
    session_key = models.CharField(max_length=64, blank=True, default='', db_index=True)
    mock_test = models.ForeignKey(MockTest, on_delete=models.CASCADE, related_name='attempts')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS, db_index=True)

    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    time_taken_seconds = models.PositiveIntegerField(default=0)

    total_questions = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    wrong_count = models.PositiveIntegerField(default=0)
    unattempted_count = models.PositiveIntegerField(default=0)
    negative_marks_deducted = models.DecimalField(max_digits=6, decimal_places=3, default=0.000)
    obtained_marks = models.DecimalField(max_digits=7, decimal_places=3, default=0.000)
    total_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0.00)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    class Meta:
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['mock_test', 'obtained_marks']),
        ]


class StudentAnswer(TimeStampedModel):
    attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(QuestionOption, on_delete=models.SET_NULL, null=True, blank=True)
    is_marked_for_review = models.BooleanField(default=False)
    is_option_e = models.BooleanField(default=False)
    is_correct = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'question'], name='unique_answer_per_attempt_question')
        ]


class DailyChallenge(TimeStampedModel):
    challenge_date = models.DateField(unique=True, db_index=True)
    title_gu = models.CharField(max_length=200)
    mock_test = models.OneToOneField(MockTest, on_delete=models.CASCADE, related_name='daily_challenge')
    question_count = models.PositiveIntegerField(default=10, choices=[(10, '10 પ્રશ્નો'), (20, '20 પ્રશ્નો')])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-challenge_date']
