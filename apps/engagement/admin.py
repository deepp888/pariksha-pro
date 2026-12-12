from django.contrib import admin
from apps.engagement.models import AuditLog, Bookmark


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'list_name_gu', 'question', 'paper', 'video', 'video_completed', 'created_at')
    list_filter = ('video_completed', 'list_name_gu')
    search_fields = ('student__username', 'list_name_gu')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'actor', 'action', 'target_model', 'target_id', 'ip_address')
    list_filter = ('action', 'target_model')
    search_fields = ('actor__username', 'action', 'target_model')
    readonly_fields = ('actor', 'action', 'target_model', 'target_id', 'details', 'ip_address', 'created_at')

    def has_add_permission(self, request):
        return False
