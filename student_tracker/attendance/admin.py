from django.contrib import admin
from .models import Course, Subject, ClassEntity, AttendanceRecord, AttendanceSession

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'level', 'duration_years')
    search_fields = ('name', 'code')

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'course', 'semester')
    list_filter = ('course', 'semester')
    search_fields = ('name', 'code')

@admin.register(ClassEntity)
class ClassEntityAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'semester', 'faculty_in_charge')
    list_filter = ('course', 'semester')

admin.site.register(AttendanceRecord)
admin.site.register(AttendanceSession)
