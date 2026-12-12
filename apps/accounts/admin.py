from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from apps.accounts.models import StudentProfile, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('PARIKSHA PRO Role', {'fields': ('role',)}),
    )


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'display_name', 'preferred_exam', 'preferred_language', 'current_streak', 'show_on_leaderboard')
    list_filter = ('preferred_language', 'preferred_exam', 'show_on_leaderboard')
    search_fields = ('user__username', 'display_name', 'district')
    filter_horizontal = ('target_exams',)
