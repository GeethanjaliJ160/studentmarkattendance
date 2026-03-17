import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_tracker.settings')
django.setup()

from attendance.models import Course, Subject

def populate():
    courses_data = [
        # UG Courses (3 Years, 6 Semesters)
        {'name': 'BCA', 'code': 'BCA', 'level': 'UG', 'duration': 3, 'specialization': None},
        {'name': 'BBA', 'code': 'BBA', 'level': 'UG', 'duration': 3, 'specialization': None},
        {'name': 'BCom Corporate Secretaryship', 'code': 'BCOM_CS', 'level': 'UG', 'duration': 3, 'specialization': 'Corporate Secretaryship'},
        {'name': 'BCom Accounting and Finance', 'code': 'BCOM_AF', 'level': 'UG', 'duration': 3, 'specialization': 'Accounting and Finance'},
        {'name': 'BCom General', 'code': 'BCOM_GEN', 'level': 'UG', 'duration': 3, 'specialization': 'General'},
        {'name': 'BA English', 'code': 'BA_ENG', 'level': 'UG', 'duration': 3, 'specialization': 'English'},
        {'name': 'BA Tamil', 'code': 'BA_TAM', 'level': 'UG', 'duration': 3, 'specialization': 'Tamil'},
        {'name': 'BA History', 'code': 'BA_HIS', 'level': 'UG', 'duration': 3, 'specialization': 'History'},
        {'name': 'BA Economics', 'code': 'BA_ECO', 'level': 'UG', 'duration': 3, 'specialization': 'Economics'},
        {'name': 'Bsc Computer Science', 'code': 'BSC_CS', 'level': 'UG', 'duration': 3, 'specialization': 'Computer Science'},
        {'name': 'Bsc Data Science', 'code': 'BSC_DS', 'level': 'UG', 'duration': 3, 'specialization': 'Data Science'},
        {'name': 'Bsc Chemistry', 'code': 'BSC_CHEM', 'level': 'UG', 'duration': 3, 'specialization': 'Chemistry'},
        {'name': 'Bsc Mathematics', 'code': 'BSC_MATH', 'level': 'UG', 'duration': 3, 'specialization': 'Mathematics'},
        {'name': 'Bsc Physics', 'code': 'BSC_PHYS', 'level': 'UG', 'duration': 3, 'specialization': 'Physics'},
        {'name': 'Bsc Botany', 'code': 'BSC_BOT', 'level': 'UG', 'duration': 3, 'specialization': 'Botany'},
        {'name': 'Bsc Zoology', 'code': 'BSC_ZOO', 'level': 'UG', 'duration': 3, 'specialization': 'Zoology'},
        
        # PG Courses (2 Years, 4 Semesters)
        {'name': 'MCA', 'code': 'MCA', 'level': 'PG', 'duration': 2, 'specialization': None},
        {'name': 'Msc Computer Science', 'code': 'MSC_CS', 'level': 'PG', 'duration': 2, 'specialization': 'Computer Science'},
        {'name': 'Msc Data Science', 'code': 'MSC_DS', 'level': 'PG', 'duration': 2, 'specialization': 'Data Science'},
        {'name': 'MBA', 'code': 'MBA', 'level': 'PG', 'duration': 2, 'specialization': None},
    ]

    for data in courses_data:
        course, created = Course.objects.get_or_create(
            code=data['code'],
            defaults={
                'name': data['name'],
                'level': data['level'],
                'duration_years': data['duration']
            }
        )
        if created:
            print(f"Created course: {course.name}")
            # Add dummy subjects for each semester
            num_semesters = data['duration'] * 2
            for sem in range(1, num_semesters + 1):
                for i in range(1, 6): # 5 subjects per semester
                    sub_name = f"{course.code} Subject {sem}.{i}"
                    sub_code = f"{course.code}{sem}0{i}"
                    Subject.objects.get_or_create(
                        code=sub_code,
                        defaults={
                            'name': sub_name,
                            'course': course,
                            'semester': sem
                        }
                    )
        else:
            print(f"Course already exists: {course.name}")

if __name__ == '__main__':
    populate()
