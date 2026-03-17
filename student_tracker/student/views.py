from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from attendance.models import AttendanceRecord, AttendanceSession, ClassEntity
from marks.models import MarkRecord
from django.utils import timezone
from django.contrib import messages
from django.db.models import Count, Q, Sum
from django.core.mail import send_mail
from django.conf import settings

def is_student(user):
    return user.is_authenticated and user.role == 'student'

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    enrolled_classes = ClassEntity.objects.filter(students=request.user)
    # Attendance Metrics
    total_present = AttendanceRecord.objects.filter(student=request.user, status='Present').count()
    total_sessions = AttendanceRecord.objects.filter(student=request.user).count()
    
    overall_perc = 0
    if total_sessions > 0:
        overall_perc = round(float(total_present) / total_sessions * 100, 1)
    
    # Marks and CGPA
    marks_aggr = MarkRecord.objects.filter(student=request.user).aggregate(
        obtained=Sum('marks_obtained'),
        total=Sum('total_marks')
    )
    
    total_obtained = marks_aggr.get('obtained') or 0
    total_possible = marks_aggr.get('total') or 0
    
    marks_percentage = 0
    cgpa_val = 0.0
    if total_possible > 0:
        marks_percentage = round(float(total_obtained) / total_possible * 100, 1)
        cgpa_val = round(float(marks_percentage) / 10, 2)
    
    # AI Forecast
    forecast = "Welcome! Attend more sessions to see your academic forecast."
    if total_possible > 0:
        if cgpa_val >= 8.5:
            forecast = "Excellent! You are on track for a Distinction. Maintain your current pace."
        elif cgpa_val >= 7.0:
            forecast = "Good performance. A bit more focus on labs could push you into the 9+ CGPA bracket."
        else:
            forecast = "Performance improvement needed. Focus on internal assessments to boost your grade."

    profile = getattr(request.user, 'student_profile', None)
    course = profile.course if profile else None

    context = {
        'overall_percentage': float(overall_perc),
        'total_present': int(total_present),
        'total_sessions': int(total_sessions),
        'attendance_color': '#ef4444' if overall_perc < 75 else '#10b981',
        'attendance_text_color': '#b91c1c' if overall_perc < 75 else '#059669',
        'enrolled_classes': enrolled_classes,
        'marks_percentage': float(marks_percentage),
        'cgpa': float(cgpa_val),
        'ai_forecast': str(forecast),
        'profile': profile,
        'course': course,
    }
    return render(request, 'student/dashboard.html', context)

@login_required
@user_passes_test(is_student)
def scan_attendance(request):
    if request.method == 'POST':
        token = request.POST.get('token')
        session = get_object_or_404(AttendanceSession, token=token)
        
        if not session.is_active():
            messages.error(request, "This session has expired.")
            return redirect('student_dashboard')
            
        # Check if student is in this class
        if request.user not in session.class_entity.students.all():
            messages.error(request, "You are not enrolled in this class.")
            return redirect('student_dashboard')
            
        # Check if already marked
        exists = AttendanceRecord.objects.filter(
            student=request.user,
            subject=session.subject,
            date=session.created_at.date()
        ).exists()
        
        if exists:
            messages.info(request, "Attendance already marked for this session.")
        else:
            AttendanceRecord.objects.create(
                student=request.user,
                subject=session.subject,
                faculty=session.faculty,
                date=session.created_at.date(),
                status='Present'
            )
            messages.success(request, f"Attendance marked for {session.subject.name}!")
            
            # Check for low attendance alert after marking
            # (In a real app, this would be more robust)
            
        return redirect('student_dashboard')
    
    return render(request, 'student/scan.html')

@login_required
@user_passes_test(is_student)
def view_marks(request):
    records = MarkRecord.objects.filter(student=request.user).order_by('-id')
    marks_data = []
    for r in records:
        percentage = round(float(r.marks_obtained) / r.total_marks * 100, 1) if r.total_marks > 0 else 0
        marks_data.append({
            'subject': r.subject.name,
            'exam_type': r.exam_type,
            'obtained': r.marks_obtained,
            'total': r.total_marks,
            'percentage': percentage,
            'status_color': '#ef4444' if percentage < 40 else 'var(--primary)'
        })
    return render(request, 'student/my_marks.html', {'marks': marks_data})
