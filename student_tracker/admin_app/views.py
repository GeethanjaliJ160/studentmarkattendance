from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum
from django.conf import settings
import os
from users.models import CustomUser, StudentProfile, FacultyProfile
from attendance.models import AttendanceRecord, Subject, ClassEntity, Course
from marks.models import MarkRecord
from users.bulk_upload import BulkUploadHandler

def is_admin(user):
    return user.is_authenticated and user.role == 'admin'

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, 'admin_app/dashboard.html')

@login_required
@user_passes_test(is_admin)
def bulk_upload_view(request):
    if request.method == 'POST':
        upload_type = request.POST.get('upload_type')
        excel_file = request.FILES.get('excel_file')
        
        if not excel_file:
            messages.error(request, 'Please select an Excel file.')
            return redirect('bulk_upload')
            
        # Save temp file
        temp_dir = os.path.join(settings.BASE_DIR, 'tmp_uploads')
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
            
        temp_path = os.path.join(temp_dir, excel_file.name)
        with open(temp_path, 'wb+') as destination:
            for chunk in excel_file.chunks():
                destination.write(chunk)
        
        handler = BulkUploadHandler()
        if upload_type == 'student':
            count, errors = handler.process_students(temp_path)
        else:
            count, errors = handler.process_faculty(temp_path)
            
        if errors:
            for err in errors[:5]: # Show first 5 errors
                messages.warning(request, err)
        
        messages.success(request, f'Successfully uploaded {count} {upload_type}s.')
        return redirect('admin_dashboard')
        
    return render(request, 'admin_app/bulk_upload.html')

# Faculty Management
@login_required
@user_passes_test(is_admin)
def manage_faculty(request):
    faculties = FacultyProfile.objects.select_related('user').all()
    return render(request, 'admin_app/manage_faculty.html', {'faculties': faculties})

@login_required
@user_passes_test(is_admin)
def add_faculty(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        employee_id = request.POST.get('employee_id')
        course_id = request.POST.get('course')
        password = request.POST.get('password')
        
        try:
            course = get_object_or_404(Course, pk=course_id) if course_id else None
            user = CustomUser.objects.create_user(username=employee_id, email=email, password=password)
            user.first_name = name
            user.role = 'faculty'
            user.save()
            FacultyProfile.objects.create(user=user, employee_id=employee_id, course=course)
            messages.success(request, f'Faculty {name} added successfully.')
            return redirect('manage_faculty')
        except Exception as e:
            messages.error(request, f'Error adding faculty: {str(e)}')
            
    courses = Course.objects.all()
    return render(request, 'admin_app/faculty_form.html', {'action': 'Add', 'courses': courses})

@login_required
@user_passes_test(is_admin)
def edit_faculty(request, pk):
    faculty = get_object_or_404(FacultyProfile, pk=pk)
    if request.method == 'POST':
        faculty.user.first_name = request.POST.get('name')
        faculty.user.email = request.POST.get('email')
        course_id = request.POST.get('course')
        new_password = request.POST.get('password')
        
        if new_password:
            faculty.user.set_password(new_password)
            
        faculty.user.save()
        if course_id:
            faculty.course = get_object_or_404(Course, pk=course_id)
        faculty.save()
        messages.success(request, 'Faculty updated successfully.')
        return redirect('manage_faculty')
        
    courses = Course.objects.all()
    return render(request, 'admin_app/faculty_form.html', {'faculty': faculty, 'action': 'Edit', 'courses': courses})

@login_required
@user_passes_test(is_admin)
def delete_faculty(request, pk):
    faculty = get_object_or_404(FacultyProfile, pk=pk)
    user = faculty.user
    faculty.delete()
    user.delete()
    messages.success(request, 'Faculty deleted successfully.')
    return redirect('manage_faculty')

# Student Management
@login_required
@user_passes_test(is_admin)
def manage_students(request):
    students = StudentProfile.objects.select_related('user').all()
    return render(request, 'admin_app/manage_students.html', {'students': students})

@login_required
@user_passes_test(is_admin)
def add_student(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        reg_no = request.POST.get('reg_no')
        course_id = request.POST.get('course')
        sem = request.POST.get('semester')
        password = request.POST.get('password')
        
        try:
            course = get_object_or_404(Course, pk=course_id) if course_id else None
            user = CustomUser.objects.create_user(username=reg_no, email=email, password=password)
            user.first_name = name
            user.role = 'student'
            user.save()
            StudentProfile.objects.create(user=user, enrollment_number=reg_no, course=course, semester=sem)
            messages.success(request, f'Student {name} added successfully.')
            return redirect('manage_students')
        except Exception as e:
            messages.error(request, f'Error adding student: {str(e)}')
            
    courses = Course.objects.all()
    return render(request, 'admin_app/student_form.html', {'action': 'Add', 'courses': courses})

@login_required
@user_passes_test(is_admin)
def edit_student(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    if request.method == 'POST':
        student.user.first_name = request.POST.get('name')
        student.user.email = request.POST.get('email')
        course_id = request.POST.get('course')
        student.semester = request.POST.get('semester')
        new_password = request.POST.get('password')
        
        if new_password:
            student.user.set_password(new_password)
            
        student.user.save()
        if course_id:
            student.course = get_object_or_404(Course, pk=course_id)
        student.save()
        messages.success(request, 'Student updated successfully.')
        return redirect('manage_students')
        
    courses = Course.objects.all()
    return render(request, 'admin_app/student_form.html', {'student': student, 'action': 'Edit', 'courses': courses})

@login_required
@user_passes_test(is_admin)
def delete_student(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    user = student.user
    student.delete()
    user.delete()
    messages.success(request, 'Student deleted successfully.')
    return redirect('manage_students')

@login_required
@user_passes_test(is_admin)
def view_student_profile(request, pk):
    student_profile = get_object_or_404(StudentProfile, pk=pk)
    user = student_profile.user
    
    # Reuse student dashboard logic
    enrolled_classes = ClassEntity.objects.filter(students=user)
    total_present = AttendanceRecord.objects.filter(student=user, status='Present').count()
    total_sessions = AttendanceRecord.objects.filter(student=user).count()
    
    overall_perc = round(float(total_present) / total_sessions * 100, 1) if total_sessions > 0 else 0
    
    marks_aggr = MarkRecord.objects.filter(student=user).aggregate(
        obtained=Sum('marks_obtained'),
        total=Sum('total_marks')
    )
    
    total_obtained = marks_aggr.get('obtained') or 0
    total_possible = marks_aggr.get('total') or 0
    
    marks_percentage = round(float(total_obtained) / total_possible * 100, 1) if total_possible > 0 else 0
    cgpa_val = round(float(marks_percentage) / 10, 2) if total_possible > 0 else 0.0
    
    context = {
        'target_user': user,
        'student_profile': student_profile,
        'overall_percentage': float(overall_perc),
        'total_present': int(total_present),
        'total_sessions': int(total_sessions),
        'enrolled_classes': enrolled_classes,
        'marks_percentage': float(marks_percentage),
        'cgpa': float(cgpa_val),
    }
    return render(request, 'admin_app/view_student_profile.html', context)
