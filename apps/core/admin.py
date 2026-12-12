from django.contrib import admin

admin.site.site_header = "PARIKSHA PRO ADMIN"
admin.site.site_title = "PARIKSHA PRO Admin Panel"
admin.site.index_title = "LRD પરીક્ષા કન્ટેન્ટ અને સ્ટુડન્ટ મેનેજમેન્ટ"

from apps.core.models import LeaderboardEntry

@admin.register(LeaderboardEntry)
class LeaderboardEntryAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "score", "total_marks", "is_active", "updated_at")
    list_editable = ("score", "is_active")
    search_fields = ("name", "city")
    list_filter = ("is_active", "city")
