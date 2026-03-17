import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_tracker.settings')
django.setup()

from users.models import CustomUser, FacultyProfile, StudentProfile
from attendance.models import Course

def populate():
    # 1. Create Random Faculty
    faculty_names = [
        "Dr. Rajesh Kumar", "Prof. Sneha Sharma", "Dr. Amit Patel", "Ms. Priya Singh",
        "Mr. Vijay Iyer", "Dr. Kavita Reddy", "Prof. Manoj Verma", "Ms. Anjali Gupta",
        "Dr. Suresh Menon", "Prof. Lakshmi Narayan"
    ]
    
    courses = list(Course.objects.all())
    if not courses:
        print("No courses found. Please run populate_all_data.py first.")
        return

    for i, name in enumerate(faculty_names):
        username = f"F{100 + i}"
        email = f"{username.lower()}@university.edu"
        
        user, created = CustomUser.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': name,
                'role': 'faculty'
            }
        )
        if created:
            user.set_password('password123')
            user.save()
            
            # Create Faculty Profile
            course = random.choice(courses)
            FacultyProfile.objects.get_or_create(
                user=user,
                defaults={
                    'employee_id': username,
                    'course': course
                }
            )
            print(f"Created Faculty: {name} assigned to {course.name}")
        else:
            print(f"Faculty already exists: {name}")

    # 2. Randomly Assign Students to Courses
    students = StudentProfile.objects.all()
    for student in students:
        if not student.course:
            student.course = random.choice(courses)
            student.save()
            print(f"Assigned student {student.user.username} to {student.course.name}")

if __name__ == '__main__':
    populate()
