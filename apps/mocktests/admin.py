from django.contrib import admin
from apps.mocktests.models import DailyChallenge, MockTest, MockTestQuestion, TestAttempt


class MockTestQuestionInline(admin.TabularInline):
    model = MockTestQuestion
    extra = 1
    raw_id_fields = ('question',)


@admin.register(MockTest)
class MockTestAdmin(admin.ModelAdmin):
    list_display = ('title_gu', 'test_type', 'examination', 'duration_minutes', 'negative_marking_enabled', 'is_published')
    list_filter = ('test_type', 'examination', 'negative_marking_enabled', 'is_published')
    search_fields = ('title_gu',)
    prepopulated_fields = {'slug': ('title_gu',)}
    inlines = [MockTestQuestionInline]


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ('student', 'mock_test', 'status', 'obtained_marks', 'total_marks', 'percentage', 'submitted_at')
    list_filter = ('status', 'mock_test')
    search_fields = ('student__username', 'mock_test__title_gu')


@admin.register(DailyChallenge)
class DailyChallengeAdmin(admin.ModelAdmin):
    list_display = ('challenge_date', 'title_gu', 'question_count', 'is_active')
    list_filter = ('is_active', 'question_count')
