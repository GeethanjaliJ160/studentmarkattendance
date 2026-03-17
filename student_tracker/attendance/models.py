from django.db import models
from users.models import CustomUser
import uuid
from django.utils import timezone
from datetime import timedelta

class Course(models.Model):
    LEVEL_CHOICES = (
        ('UG', 'Undergraduate'),
        ('PG', 'Postgraduate'),
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=20, unique=True)
    level = models.CharField(max_length=2, choices=LEVEL_CHOICES)
    duration_years = models.IntegerField(default=3)

    def __str__(self):
        return f"{self.name} ({self.code})"

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subjects', null=True, blank=True)
    semester = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.name} ({self.code}) - Sem {self.semester}"

class ClassEntity(models.Model):
    name = models.CharField(max_length=50) # e.g. CS-A
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='classes', null=True, blank=True)
    semester = models.IntegerField()
    subjects = models.ManyToManyField(Subject)
    faculty_in_charge = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'faculty'}, related_name="managed_classes")
    students = models.ManyToManyField(CustomUser, limit_choices_to={'role': 'student'}, related_name='enrolled_classes', blank=True)

    def __str__(self):
        return f"{self.name} - {self.course.code if self.course else 'No Course'} - Sem {self.semester}"

class AttendanceRecord(models.Model):
    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent')
    )
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'student'}, related_name="attendance_records")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='attendance_marked', limit_choices_to={'role': 'faculty'})
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.student.username} - {self.subject.code} - {self.date} - {self.status}"

class AttendanceSession(models.Model):
    class_entity = models.ForeignKey(ClassEntity, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'faculty'})
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_active(self):
        return timezone.now() < self.expires_at

    def __str__(self):
        return f"Session: {self.class_entity.name} - {self.subject.name} ({self.created_at})"
