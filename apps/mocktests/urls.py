from django.urls import path
from apps.mocktests import views

app_name = 'mocktests'

urlpatterns = [
    path('', views.test_list, name='list'),
    path('<slug:slug>/start/', views.start_test, name='start'),
    path('attempt/<int:attempt_id>/', views.take_test, name='take'),
    path('attempt/<int:attempt_id>/save/', views.save_answer, name='save_answer'),
    path('attempt/<int:attempt_id>/submit/', views.submit_test, name='submit'),
    path('attempt/<int:attempt_id>/result/', views.test_result, name='result'),
    path('attempt/<int:attempt_id>/result/pdf/', views.download_result_pdf, name='result_pdf'),
]
