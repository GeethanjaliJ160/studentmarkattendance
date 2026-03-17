from django.urls import path
from student import views

urlpatterns = [
    path('', views.student_dashboard, name='student_dashboard'),
    path('scan/', views.scan_attendance, name='student_scan_attendance'),
    path('my-marks/', views.view_marks, name='student_view_marks'),
]
