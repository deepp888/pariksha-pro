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


# --- ₹88 Lifetime PRO 1-Click Approval ---
from django.utils import timezone as _pp_tz
from apps.accounts.models import SubscriptionPayment, StudentProfile as _PPProfile


@admin.action(description="Approve selected payments & Unlock Lifetime PRO (₹88)")
def approve_lifetime_pro(modeladmin, request, queryset):
    now = _pp_tz.now()
    count = 0
    for pay in queryset:
        pay.status = SubscriptionPayment.Status.APPROVED
        pay.verified_at = now
        pay.save(update_fields=['status', 'verified_at'])
        prof, _ = _PPProfile.objects.get_or_create(user=pay.user)
        prof.is_lifetime_pro = True
        prof.pro_activated_at = now
        prof.save(update_fields=['is_lifetime_pro', 'pro_activated_at'])
        count += 1
    modeladmin.message_user(request, f"{count} student(s) ka ₹88 Lifetime PRO unlock ho gaya!")


@admin.register(SubscriptionPayment)
class SubscriptionPaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'utr_number', 'upi_sender_name', 'status', 'created_at', 'verified_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'user__email', 'utr_number', 'upi_sender_name')
    actions = [approve_lifetime_pro]
