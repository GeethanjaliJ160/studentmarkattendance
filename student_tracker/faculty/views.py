from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from attendance.models import Course, ClassEntity, Subject, AttendanceSession, AttendanceRecord
from django.utils import timezone
from datetime import timedelta
import uuid

def is_faculty(user):
    return user.is_authenticated and user.role == 'faculty'

@login_required
@user_passes_test(is_faculty)
def faculty_dashboard(request):
    managed_classes = ClassEntity.objects.filter(faculty_in_charge=request.user)
    
    class_stats = []
    for cls in managed_classes:
        # Calculate attendance percentage for this class
        # (Average of all students in all subjects for this class)
        students = cls.students.all()
        subjects = cls.subjects.all()
        
        total_present = AttendanceRecord.objects.filter(
            student__in=students, 
            subject__in=subjects,
            status='Present'
        ).count()
        total_sessions = AttendanceRecord.objects.filter(
            student__in=students, 
            subject__in=subjects
        ).count()
        
        avg_perc = 0
        if total_sessions > 0:
            avg_perc = round(float(total_present) / total_sessions * 100, 1)
            
        class_stats.append({
            'name': cls.name,
            'course': cls.course.code if cls.course else 'N/A',
            'attendance_perc': avg_perc
        })
        
    return render(request, 'faculty/dashboard.html', {
        'class_stats': class_stats,
        'managed_classes': managed_classes
    })

@login_required
@user_passes_test(is_faculty)
def assigned_classes(request):
    classes = ClassEntity.objects.filter(faculty_in_charge=request.user).select_related('course')
    return render(request, 'faculty/assigned_classes.html', {'classes': classes})

@login_required
@user_passes_test(is_faculty)
def mark_attendance(request):
    classes = ClassEntity.objects.filter(faculty_in_charge=request.user)
    return render(request, 'faculty/mark_attendance.html', {'classes': classes})

@login_required
@user_passes_test(is_faculty)
def create_attendance_session(request):
    if request.method == 'POST':
        class_id = request.POST.get('class_id')
        subject_id = request.POST.get('subject_id')
        minutes = int(request.POST.get('minutes', 5))
        
        class_obj = get_object_or_404(ClassEntity, id=class_id, faculty_in_charge=request.user)
        subject_obj = get_object_or_404(Subject, id=subject_id)
        
        expires_at = timezone.now() + timedelta(minutes=minutes)
        
        session = AttendanceSession.objects.create(
            class_entity=class_obj,
            subject=subject_obj,
            faculty=request.user,
            expires_at=expires_at
        )
        # For simplicity, we'll redirect back with the token. 
        # In a real app, this might be an AJAX call.
        return redirect(f"{request.path}?session_token={session.token}")
    
    return redirect('faculty_mark_attendance')

@login_required
@user_passes_test(is_faculty)
def get_roster(request):
    class_id = request.GET.get('class_id')
    subject_id = request.GET.get('subject_id')
    date = request.GET.get('date')
    
    class_obj = get_object_or_404(ClassEntity, id=class_id, faculty_in_charge=request.user)
    students = class_obj.students.all()
    
    # Check current status for these students on this date/subject
    records = AttendanceRecord.objects.filter(subject_id=subject_id, date=date, student__in=students)
    status_map = {r.student_id: r.status for r in records}
    
    context = {
        'students': students,
        'status_map': status_map,
        'subject_id': subject_id,
        'date': date,
    }
    return render(request, 'faculty/roster_fragment.html', context)

@login_required
@user_passes_test(is_faculty)
def mark_attendance_manual(request):
    if request.method == 'POST':
        subject_id = request.POST.get('subject_id')
        date = request.POST.get('date')
        student_ids = request.POST.getlist('student_ids')
        present_ids = request.POST.getlist('present_ids') # Checkboxes
        
        subject = get_object_or_404(Subject, id=subject_id)
        
        for student_id in student_ids:
            status = 'Present' if student_id in present_ids else 'Absent'
            AttendanceRecord.objects.update_or_create(
                student_id=student_id,
                subject=subject,
                date=date,
                defaults={'status': status, 'faculty': request.user}
            )
            
        return redirect('faculty_mark_attendance')
    return redirect('faculty_mark_attendance')

@login_required
@user_passes_test(is_faculty)
def update_marks(request):
    classes = ClassEntity.objects.filter(faculty_in_charge=request.user)
    return render(request, 'faculty/update_marks.html', {'classes': classes})

@login_required
@user_passes_test(is_faculty)
def get_mark_roster(request):
    class_id = request.GET.get('class_id')
    subject_id = request.GET.get('subject_id')
    exam_type = request.GET.get('exam_type')
    
    class_obj = get_object_or_404(ClassEntity, id=class_id, faculty_in_charge=request.user)
    students = class_obj.students.all()
    
    from marks.models import MarkRecord
    records = MarkRecord.objects.filter(subject_id=subject_id, exam_type=exam_type, student__in=students)
    marks_map = {r.student_id: (r.marks_obtained, r.total_marks) for r in records}
    
    context = {
        'students': students,
        'marks_map': marks_map,
        'subject_id': subject_id,
        'exam_type': exam_type,
    }
    return render(request, 'faculty/mark_roster_fragment.html', context)

@login_required
@user_passes_test(is_faculty)
def save_student_mark(request):
    """Saves mark for a single student (AJAX)"""
    if request.method == 'POST':
        from marks.models import MarkRecord
        student_id = request.POST.get('student_id')
        subject_id = request.POST.get('subject_id')
        exam_type = request.POST.get('exam_type')
        marks_obtained = request.POST.get('marks_obtained')
        total_marks = request.POST.get('total_marks')
        
        subject = get_object_or_404(Subject, id=subject_id)
        
        MarkRecord.objects.update_or_create(
            student_id=student_id,
            subject=subject,
            exam_type=exam_type,
            defaults={'marks_obtained': marks_obtained, 'total_marks': total_marks}
        )
        return render(request, 'faculty/mark_save_success.html')
    return redirect('faculty_update_marks')
