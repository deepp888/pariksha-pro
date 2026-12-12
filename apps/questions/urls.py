from django.urls import path
from apps.questions import views

app_name = 'questions'

urlpatterns = [
    path('', views.question_bank, name='bank'),
]
