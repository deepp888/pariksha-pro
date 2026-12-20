from django.views.generic import RedirectView
from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from apps.core import views as core_views
from apps.mocktests import views as mocktest_views

admin.site.site_header = "PARIKSHA PRO — Admin Panel"
admin.site.site_title = "PARIKSHA PRO Admin"
admin.site.index_title = "PARIKSHA PRO પ્લેટફોર્મ મેનેજમેન્ટ"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.home, name='home'),
    path('lrd-guide/', core_views.lrd_guide, name='lrd_guide'),
    path('leaderboard/', core_views.live_leaderboard, name='live_leaderboard'),
    path('daily-challenge/', mocktest_views.daily_challenge_go, name='daily_challenge_go'),
    path('daily-quiz/', RedirectView.as_view(pattern_name='daily_challenge_go', permanent=False)),
    path('pro-upgrade/', core_views.pro_upgrade, name='pro_upgrade'),
    path('manifest.json', core_views.pwa_manifest, name='pwa_manifest'),
    path('sw.js', core_views.pwa_service_worker, name='pwa_sw'),
    path('accounts/', include('apps.accounts.urls')),
    path('exams/', include('apps.exams.urls')),
    path('resources/', include('apps.resources.urls')),
    path('questions/', include('apps.questions.urls')),
    path('mocktests/', include('apps.mocktests.urls')),
    path('engagement/', include('apps.engagement.urls')),
    path('about/', core_views.about, name='about'),
    path('contact/', core_views.contact, name='contact'),
    path('privacy-policy/', core_views.privacy, name='privacy'),
    path('terms/', core_views.terms, name='terms'),
    path('disclaimer/', core_views.disclaimer, name='disclaimer'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


