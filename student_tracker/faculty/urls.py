from django.urls import path
from faculty import views

urlpatterns = [
    path('', views.faculty_dashboard, name='faculty_dashboard'),
    path('assigned-classes/', views.assigned_classes, name='faculty_assigned_classes'),
    path('mark-attendance/', views.mark_attendance, name='faculty_mark_attendance'),
    path('create-session/', views.create_attendance_session, name='faculty_create_session'),
    path('get-roster/', views.get_roster, name='faculty_get_roster'),
    path('mark-manual/', views.mark_attendance_manual, name='faculty_mark_manual'),
    path('get-mark-roster/', views.get_mark_roster, name='faculty_get_mark_roster'),
    path('save-student-mark/', views.save_student_mark, name='faculty_save_student_mark'),
    path('update-marks/', views.update_marks, name='faculty_update_marks'),
]
