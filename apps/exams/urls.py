from django.urls import path
from apps.exams import views

app_name = 'exams'

urlpatterns = [
    path('', views.exam_list, name='list'),
    path('<slug:slug>/', views.exam_detail, name='detail'),
]
