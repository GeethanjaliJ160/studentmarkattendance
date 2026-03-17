import openpyxl
from users.models import CustomUser, StudentProfile, FacultyProfile
from attendance.models import Course
from django.db import transaction

class BulkUploadHandler:
    @staticmethod
    def process_students(file_path):
        """
        Expects Excel with columns: Full Name, Email, Reg No, Course Name, Semester
        """
        wb = openpyxl.load_workbook(file_path)
        sheet = wb.active
        
        created_count = 0
        errors = []
        
        with transaction.atomic():
            for row in sheet.iter_rows(min_row=2, values_only=True):
                full_name, email, reg_no, dept, sem = row
                if not reg_no or not email:
                    continue
                
                try:
                    if CustomUser.objects.filter(username=reg_no).exists() or CustomUser.objects.filter(email=email).exists():
                        errors.append(f"User {reg_no} or email {email} already exists.")
                        continue
                        
                    user = CustomUser.objects.create_user(
                        username=str(reg_no), 
                        email=email, 
                        password="college12#" # Default password
                    )
                    user.first_name = full_name
                    user.role = 'student'
                    user.save()
                    
                    course = Course.objects.filter(name__iexact=dept).first() if dept else None
                    StudentProfile.objects.create(
                        user=user,
                        enrollment_number=str(reg_no),
                        course=course,
                        semester=int(sem or 1)
                    )
                    created_count += 1
                except Exception as e:
                    errors.append(f"Error processing {reg_no}: {str(e)}")
                    
        return created_count, errors

    @staticmethod
    def process_faculty(file_path):
        """
        Expects Excel with columns: Full Name, Email, Employee ID, Course Name
        """
        wb = openpyxl.load_workbook(file_path)
        sheet = wb.active
        
        created_count = 0
        errors = []
        
        with transaction.atomic():
            for row in sheet.iter_rows(min_row=2, values_only=True):
                full_name, email, emp_id, dept = row
                if not emp_id or not email:
                    continue
                
                try:
                    if CustomUser.objects.filter(username=emp_id).exists() or CustomUser.objects.filter(email=email).exists():
                        errors.append(f"User {emp_id} or email {email} already exists.")
                        continue
                        
                    user = CustomUser.objects.create_user(
                        username=str(emp_id), 
                        email=email, 
                        password="college12#"
                    )
                    user.first_name = full_name
                    user.role = 'faculty'
                    user.save()
                    
                    course = Course.objects.filter(name__iexact=dept).first() if dept else None
                    FacultyProfile.objects.create(
                        user=user,
                        employee_id=str(emp_id),
                        course=course
                    )
                    created_count += 1
                except Exception as e:
                    errors.append(f"Error processing {emp_id}: {str(e)}")
                    
        return created_count, errors
