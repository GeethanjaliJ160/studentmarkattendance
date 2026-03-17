import os
import django
import random
from datetime import datetime, timedelta

# Setup django environment
import sys
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_tracker.settings')
django.setup()

from users.models import CustomUser, StudentProfile, FacultyProfile
from attendance.models import Subject, ClassEntity, AttendanceRecord, Course
from marks.models import MarkRecord

def populate():
    print("Populating dummy data...")
    
    # Create Subjects
    subjects_data = ['Mathematics', 'Physics', 'Computer Science', 'Data Structures', 'AI & ML']
    subjects = []
    for s_name in subjects_data:
        sub, _ = Subject.objects.get_or_create(name=s_name, code=s_name[:3].upper() + str(random.randint(100, 999)))
        subjects.append(sub)

    # Create Course
    course, _ = Course.objects.get_or_create(name='B.E. Computer Science', level='B.E')
    
    # Create Faculty
    faculty_user, _ = CustomUser.objects.get_or_create(
        username='FAC001', 
        defaults={'email': 'faculty@university.com', 'role': 'faculty', 'first_name': 'Prof. Dr. Smith'}
    )
    if _:
        faculty_user.set_password('Password@123')
        faculty_user.save()
        FacultyProfile.objects.get_or_create(user=faculty_user, employee_id='FAC001', defaults={'course': course})

    # Create Class
    class_obj, _ = ClassEntity.objects.get_or_create(name='CS-2024', semester=4, defaults={'faculty_in_charge': faculty_user})
    for sub in subjects:
        class_obj.subjects.add(sub)
    
    # Create Students
    for i in range(1, 51):
        reg_no = f"STU2024{i:03d}"
        email = f"student{i}@university.com"
        
        if not CustomUser.objects.filter(username=reg_no).exists():
            user = CustomUser.objects.create_user(username=reg_no, email=email, password='Password@123')
            user.first_name = f"Student {i}"
            user.role = 'student'
            user.save()
            
            profile = StudentProfile.objects.create(user=user, enrollment_number=reg_no, course=course, semester=4)
            class_obj.students.add(user)
            
            # Create Attendance
            for sub in subjects:
                for d in range(1, 11):
                    date = datetime.now().date() - timedelta(days=d)
                    status = 'Present' if random.random() > 0.15 else 'Absent'
                    AttendanceRecord.objects.create(student=user, subject=sub, date=date, status=status, faculty=faculty_user)
            
            # Create Marks
            for sub in subjects:
                for exam in ['Internal 1', 'Internal 2', 'Internal 3']:
                    total = 50.0
                    marks = random.randint(30, 50)
                    MarkRecord.objects.create(student=user, subject=sub, exam_type=exam, marks_obtained=marks, total_marks=total)
            
            if i % 10 == 0:
                print(f"Created {i} students...")

    print("Success! 50 students with history created.")

if __name__ == '__main__':
    populate()
