from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

@csrf_exempt
def chatbot_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').lower()
            
            if not request.user.is_authenticated:
                return JsonResponse({'reply': "I am your AI assistant. Please log in to see your personalized academic data.", 'action': 'login'})

            user = request.user
            response = "I'm your academic assistant. Try asking about your attendance, marks, or navigating the platform!"
            action = None

            # Navigation
            if 'login' in user_message or 'sign in' in user_message:
                response = "Redirecting you to the login page..."
                action = 'login'
            elif 'signup' in user_message or 'register' in user_message:
                response = "Taking you to the registration page..."
                action = 'signup'

            # Student Data
            elif user.role == 'student':
                from attendance.models import AttendanceRecord
                from marks.models import MarkRecord
                
                if 'attendance' in user_message:
                    present = AttendanceRecord.objects.filter(student=user, status='present').count()
                    total = AttendanceRecord.objects.filter(student=user).count()
                    if total > 0:
                        perc = round((present / total * 100), 1)
                        if perc < 75:
                            status_msg = "You should attend more classes to be safe."
                        else:
                            status_msg = "Great job staying regular!"
                        response = f"Your attendance is currently {perc}% ({present}/{total} sessions). {status_msg}"
                    else:
                        response = "I don't see any attendance records for you yet."
                
                elif 'mark' in user_message or 'score' in user_message or 'result' in user_message:
                    marks = MarkRecord.objects.filter(student=user)
                    if marks.exists():
                        total_mo = sum(m.marks_obtained for m in marks)
                        total_tm = sum(m.total_marks for m in marks)
                        perc = round((total_mo / total_tm * 100), 1)
                        response = f"Your aggregate performance is {perc}%. You have {marks.count()} recorded assessments."
                    else:
                        response = "No mark records found for your account yet."

            return JsonResponse({'reply': response, 'action': action})
        except Exception as e:
            return JsonResponse({'reply': 'Sorry, I encountered an error checking that.'})
            
    return JsonResponse({'error': 'Invalid request'}, status=400)
