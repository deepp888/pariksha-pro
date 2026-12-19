from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.core.models import TimeStampedModel


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'વિદ્યાર્થી (Student)'
        REVIEWER = 'reviewer', 'વિષય નિષ્ણાત (Reviewer)'
        ADMIN = 'admin', 'એડમિન (Admin)'

    email = models.EmailField(unique=True, null=True, blank=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT, db_index=True)

    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class StudentProfile(TimeStampedModel):
    class LanguageChoices(models.TextChoices):
        GUJARATI = 'gu', 'ગુજરાતી'
        ENGLISH = 'en', 'English'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=80, blank=True, help_text="લીડરબોર્ડ માટે ગોપનીયતા-સુરક્ષિત નામ")
    preferred_exam = models.ForeignKey('exams.Examination', on_delete=models.SET_NULL, null=True, blank=True, related_name='target_students')
    target_exams = models.ManyToManyField('exams.Examination', blank=True, related_name='aspirants')
    preferred_language = models.CharField(max_length=5, choices=LanguageChoices.choices, default=LanguageChoices.GUJARATI)
    district = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to='profiles/', blank=True, null=True)
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_practice_date = models.DateField(null=True, blank=True)
    show_on_leaderboard = models.BooleanField(default=True)
    is_lifetime_pro = models.BooleanField(default=False, db_index=True)
    pro_activated_at = models.DateTimeField(null=True, blank=True)

    def get_public_name(self):
        return self.display_name or self.user.first_name or f"વિદ્યાર્થી #{self.user.id}"

    def __str__(self):
        return f"Profile: {self.user.username}"


class SubscriptionPayment(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending Verification'
        APPROVED = 'approved', 'Approved (Lifetime PRO)'
        REJECTED = 'rejected', 'Rejected'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscription_payments')
    amount = models.PositiveIntegerField(default=88)
    utr_number = models.CharField(max_length=40, unique=True, help_text="12-digit UPI UTR / Reference Number")
    upi_sender_name = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Subscription Payment (₹88 PRO)'
        verbose_name_plural = 'Subscription Payments (₹88 PRO)'

    def save(self, *args, **kwargs):
        from django.utils import timezone
        if self.status == self.Status.APPROVED and not self.verified_at:
            self.verified_at = timezone.now()
        super().save(*args, **kwargs)
        if self.status == self.Status.APPROVED:
            prof, _ = StudentProfile.objects.get_or_create(user=self.user)
            if not prof.is_lifetime_pro:
                prof.is_lifetime_pro = True
                prof.pro_activated_at = self.verified_at or timezone.now()
                prof.save(update_fields=["is_lifetime_pro", "pro_activated_at"])

    def __str__(self):
        return f"{self.user.username} | ₹{self.amount} | UTR: {self.utr_number} ({self.status})"
