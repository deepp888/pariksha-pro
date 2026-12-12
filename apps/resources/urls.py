from django.urls import path
from apps.resources import views

app_name = 'resources'

urlpatterns = [
    path('current-affairs/', views.current_affairs_view, name='current_affairs'),
    path('papers/', views.paper_list, name='paper_list'),
    path('papers/<int:pk>/', views.paper_detail, name='paper_detail'),
    path('videos/', views.video_list, name='video_list'),
    path('videos/<int:pk>/', views.video_detail, name='video_detail'),
    path('videos/<int:pk>/bookmark/', views.toggle_video_bookmark, name='toggle_video_bookmark'),
    path('videos/<int:pk>/complete/', views.toggle_video_completed, name='toggle_video_completed'),
    path('materials/', views.material_list, name='material_list'),
    path('materials/<int:pk>/', views.material_detail, name='material_detail'),
]
