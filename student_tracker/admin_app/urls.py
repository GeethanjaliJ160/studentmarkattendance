from django.urls import path
from admin_app import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('bulk-upload/', views.bulk_upload_view, name='bulk_upload'),
    
    # Faculty Management
    path('faculty/', views.manage_faculty, name='manage_faculty'),
    path('faculty/add/', views.add_faculty, name='add_faculty'),
    path('faculty/edit/<int:pk>/', views.edit_faculty, name='edit_faculty'),
    path('faculty/delete/<int:pk>/', views.delete_faculty, name='delete_faculty'),
    
    # Student Management
    path('student/', views.manage_students, name='manage_students'),
    path('student/add/', views.add_student, name='add_student'),
    path('student/edit/<int:pk>/', views.edit_student, name='edit_student'),
    path('student/delete/<int:pk>/', views.delete_student, name='delete_student'),
    path('student/profile/<int:pk>/', views.view_student_profile, name='view_student_profile'),
]
