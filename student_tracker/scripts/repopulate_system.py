import os
import django
import random
from datetime import datetime, timedelta

# Setup django environment
import sys
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_tracker.settings')
django.setup()

from django.contrib.auth import get_user_model
from users.models import StudentProfile, FacultyProfile
from attendance.models import Course, Subject, ClassEntity, AttendanceRecord
from marks.models import MarkRecord

User = get_user_model()

def clear_data():
    print("Cleaning existing dynamic data...")
    AttendanceRecord.objects.all().delete()
    MarkRecord.objects.all().delete()
    ClassEntity.objects.all().delete()
    Subject.objects.all().delete()
    StudentProfile.objects.all().delete()
    FacultyProfile.objects.all().delete()
    # Delete non-admin users
    User.objects.exclude(role='admin').delete()
    Course.objects.all().delete()

def populate():
    # It's better to clear data for a consistent random demo as requested
    clear_data() 
    
    courses_data = [
        {'name': 'BCA (Bachelor of Computer Applications)', 'code': 'BCA', 'level': 'UG'},
        {'name': 'BBA (Bachelor of Business Administration)', 'code': 'BBA', 'level': 'UG'},
        {'name': 'BSC (Data Science)', 'code': 'BSC-DS', 'level': 'UG'},
        {'name': 'MCA (Master of Computer Applications)', 'code': 'MCA', 'level': 'PG'},
    ]

    print("Creating Courses and Subjects...")
    all_courses = []
    for cd in courses_data:
        course, _ = Course.objects.get_or_create(code=cd['code'], defaults=cd)
        all_courses.append(course)
        
        # Create 5 subjects per semester for 2 semesters
        for sem in [1, 2]:
            for i in range(1, 6):
                Subject.objects.get_or_create(
                    code=f"{course.code}-{sem}0{i}",
                    defaults={
                        'name': f"{course.code} Subject {sem}0{i}",
                        'course': course,
                        'semester': sem
                    }
                )

    print("Creating Faculty...")
    faculty_list = []
    for course in all_courses:
        for i in range(1, 4):
            username = f"FAC_{course.code}_{i}"
            email = f"fac_{course.code}_{i}@university.edu"
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': f"Prof. {course.code} Expert {i}",
                    'role': 'faculty'
                }
            )
            if created:
                user.set_password('college12#')
                user.save()
            
            profile, _ = FacultyProfile.objects.get_or_create(
                user=user,
                defaults={'employee_id': f"EMP{course.code}{i:03d}", 'course': course}
            )
            faculty_list.append(user)

    print("Creating Students and Classes...")
    for course in all_courses:
        for sem in [1, 2]:
            # Create a class for this course and semester
            class_name = f"{course.code}-SEM{sem}-A"
            faculty_in_charge = random.choice([f for f in faculty_list if f.faculty_profile.course == course])
            
            class_obj, created = ClassEntity.objects.get_or_create(
                name=class_name,
                course=course,
                semester=sem,
                defaults={'faculty_in_charge': faculty_in_charge}
            )
            if not created and not class_obj.faculty_in_charge:
                class_obj.faculty_in_charge = faculty_in_charge
                class_obj.save()
            
            # Add subjects to class
            subjects = Subject.objects.filter(course=course, semester=sem)
            class_obj.subjects.set(subjects)
            
            # Create 15 students per class
            for i in range(1, 16):
                stu_username = f"STU_{course.code}_{sem}_{i:02d}"
                stu_email = f"stu_{stu_username.lower()}@student.edu"
                user, created = User.objects.get_or_create(
                    username=stu_username,
                    defaults={
                        'email': stu_email,
                        'first_name': f"Student {course.code} {i}",
                        'role': 'student'
                    }
                )
                if created:
                    user.set_password('college12#')
                    user.save()
                
                StudentProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'enrollment_number': f"REG{random.randint(100000, 999999)}",
                        'course': course,
                        'semester': sem
                    }
                )
                class_obj.students.add(user)

    print("Generating Academic History (Marks and Attendance)...")
    all_students = User.objects.filter(role='student')
    today = datetime.now().date()
    
    for student in all_students:
        profile = student.student_profile
        course = profile.course
        semester = profile.semester
        
        # Get class and subjects
        class_obj = student.enrolled_classes.first()
        if not class_obj: continue
        
        subjects = class_obj.subjects.all()
        faculty = class_obj.faculty_in_charge
        
        if not faculty:
            # Fallback if somehow still missing
            faculty = User.objects.filter(role='faculty', faculty_profile__course=course).first()
            if not faculty:
                # Absolute fallback
                faculty = User.objects.filter(role='faculty').first()
        
        if not faculty:
            print(f"Skipping student {student.username} - no faculty available.")
            continue
            
        for subject in subjects:
            # 1. Attendance for last 30 days
            for d in range(1, 31):
                date = today - timedelta(days=d)
                # Skip weekends
                if date.weekday() >= 5: continue
                
                # Random status with 85% attendance bias
                status = 'Present' if random.random() < 0.85 else 'Absent'
                AttendanceRecord.objects.get_or_create(
                    student=student,
                    subject=subject,
                    date=date,
                    defaults={'status': status, 'faculty': faculty}
                )
            
            # 2. Marks for Internal 1, 2, 3
            for exam in ['Internal 1', 'Internal 2', 'Internal 3']:
                # Random marks between 40 and 100
                obtained = random.randint(40, 98) + random.random()
                MarkRecord.objects.get_or_create(
                    student=student,
                    subject=subject,
                    exam_type=exam,
                    defaults={'marks_obtained': round(obtained, 1), 'total_marks': 100.0}
                )

    print("\nSuccess! System repopulated with:")
    print(f"- {Course.objects.count()} Courses")
    print(f"- {Subject.objects.count()} Subjects")
    print(f"- {User.objects.filter(role='faculty').count()} Faculty Members")
    print(f"- {User.objects.filter(role='student').count()} Students")
    print(f"- {AttendanceRecord.objects.count()} Attendance Records")
    print(f"- {MarkRecord.objects.count()} Mark Records")

if __name__ == '__main__':
    populate()
