from apps.core import views as core_views
from django.urls import path
from apps.engagement import views

app_name = 'engagement'

urlpatterns = [
    path('bookmarks/', views.bookmarks_view, name='bookmarks'),
    path('bookmarks/question/<int:question_id>/toggle/', views.toggle_question_bookmark, name='toggle_question_bookmark'),
    path('bookmarks/paper/<int:paper_id>/toggle/', views.toggle_paper_bookmark, name='toggle_paper_bookmark'),
    path('leaderboard/', core_views.live_leaderboard, name='leaderboard'),
    path('daily-challenge/', views.daily_challenge_view, name='daily_challenge'),
]
