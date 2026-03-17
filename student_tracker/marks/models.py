from django.db import models
from users.models import CustomUser
from attendance.models import Subject

class MarkRecord(models.Model):
    EXAM_CHOICES = (
        ('Internal 1', 'Internal 1'),
        ('Internal 2', 'Internal 2'),
        ('Internal 3', 'Internal 3'),
        ('Semester 1', 'Semester 1'),
        ('Semester 2', 'Semester 2'),
        ('Semester 3', 'Semester 3'),
        ('Semester 4', 'Semester 4'),
        ('Semester 5', 'Semester 5'),
        ('Semester 6', 'Semester 6'),
        ('Semester 7', 'Semester 7'),
        ('Semester 8', 'Semester 8'),
    )
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'student'}, related_name="marks_records")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    exam_type = models.CharField(max_length=50, choices=EXAM_CHOICES)
    marks_obtained = models.FloatField()
    total_marks = models.FloatField(default=100.0)

    class Meta:
        unique_together = ('student', 'subject', 'exam_type')

    def __str__(self):
        return f"{self.student.username} - {self.subject.code} - {self.exam_type}: {self.marks_obtained}/{self.total_marks}"
