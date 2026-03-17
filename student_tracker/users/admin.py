from django.contrib import admin
from users.models import CustomUser, StudentProfile, FacultyProfile

admin.site.register(CustomUser)
admin.site.register(StudentProfile)
admin.site.register(FacultyProfile)
