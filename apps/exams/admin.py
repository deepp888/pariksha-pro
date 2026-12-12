from django.contrib import admin
from apps.exams.models import Examination, ExamPattern, Notification, Subject, Topic


class ExamPatternInline(admin.TabularInline):
    model = ExamPattern
    extra = 1


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 1
    prepopulated_fields = {'slug': ('name_gu',)}


@admin.register(Examination)
class ExaminationAdmin(admin.ModelAdmin):
    list_display = ('name_gu', 'conducting_body', 'is_popular', 'is_active', 'display_order')
    list_filter = ('is_popular', 'is_active', 'conducting_body')
    search_fields = ('name_gu', 'name_en', 'conducting_body')
    prepopulated_fields = {'slug': ('name_en',)}
    inlines = [ExamPatternInline]


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name_gu', 'name_en', 'is_active', 'display_order')
    list_filter = ('is_active',)
    search_fields = ('name_gu', 'name_en')
    prepopulated_fields = {'slug': ('name_en',)}
    filter_horizontal = ('examinations',)
    inlines = [TopicInline]


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('name_gu', 'subject', 'is_active', 'display_order')
    list_filter = ('subject', 'is_active')
    search_fields = ('name_gu',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title_gu', 'category', 'examination', 'is_verified', 'is_published', 'published_date')
    list_filter = ('category', 'is_verified', 'is_published')
    search_fields = ('title_gu', 'summary_gu')
