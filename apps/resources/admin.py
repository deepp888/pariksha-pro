from django.contrib import admin
from apps.resources.models import AnswerKey, CurrentAffairsNote, PreviousPaper, StudyMaterial, VideoLecture


class AnswerKeyInline(admin.TabularInline):
    model = AnswerKey
    extra = 1


@admin.register(PreviousPaper)
class PreviousPaperAdmin(admin.ModelAdmin):
    list_display = ('title_gu', 'examination', 'exam_year', 'paper_type', 'is_official_verified', 'allow_download', 'is_published')
    list_filter = ('exam_year', 'paper_type', 'is_official_verified', 'is_published')
    search_fields = ('title_gu', 'official_source_url')
    inlines = [AnswerKeyInline]
    actions = ['mark_official_verified_and_publish', 'unpublish_papers']

    @admin.action(description='અધિકૃત ચકાસાયેલ (Official Verified) અને Publish કરો')
    def mark_official_verified_and_publish(self, request, queryset):
        count = queryset.update(is_official_verified=True, is_published=True, paper_type=PreviousPaper.PaperType.PYQ)
        self.message_user(request, f"{count} પ્રશ્નપત્રો Official Verified અને Publish થયા.")

    @admin.action(description='પસંદ કરેલ પ્રશ્નપત્રો Unpublish કરો')
    def unpublish_papers(self, request, queryset):
        count = queryset.update(is_published=False)
        self.message_user(request, f"{count} પ્રશ્નપત્રો Unpublish થયા.")


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ('title_gu', 'category', 'subject', 'source_name', 'published_date', 'allow_download', 'is_published')
    list_filter = ('category', 'subject', 'is_published')
    search_fields = ('title_gu', 'source_name')
    filter_horizontal = ('examinations',)
    actions = ['publish_materials', 'unpublish_materials']

    @admin.action(description='પસંદ કરેલ નોટ્સ Publish કરો')
    def publish_materials(self, request, queryset):
        count = queryset.update(is_published=True)
        self.message_user(request, f"{count} અભ્યાસ સામગ્રી Publish થઈ.")

    @admin.action(description='પસંદ કરેલ નોટ્સ Unpublish કરો')
    def unpublish_materials(self, request, queryset):
        count = queryset.update(is_published=False)
        self.message_user(request, f"{count} અભ્યાસ સામગ્રી Unpublish થઈ.")


@admin.register(VideoLecture)
class VideoLectureAdmin(admin.ModelAdmin):
    list_display = ('title_gu', 'subject', 'channel_name', 'embed_allowed', 'is_verified', 'is_published')
    list_filter = ('subject', 'embed_allowed', 'is_verified', 'is_published')
    search_fields = ('title_gu', 'channel_name', 'youtube_video_id')
    filter_horizontal = ('examinations',)


@admin.register(CurrentAffairsNote)
class CurrentAffairsNoteAdmin(admin.ModelAdmin):
    list_display = ('title_gu', 'category', 'event_date', 'is_published')
    list_filter = ('category', 'event_date', 'is_published')
    search_fields = ('title_gu', 'summary_gu')
