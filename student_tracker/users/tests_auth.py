from django.test import TestCase, Client
from django.urls import reverse
from users.models import CustomUser, StudentProfile, FacultyProfile

class AuthTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_email = "student@example.com"
        self.faculty_email = "faculty@example.com"
        self.password = "password123"

    def test_student_signup_and_login(self):
        # Signup as student
        response = self.client.post(reverse('signup'), {
            'full_name': 'Test Student',
            'email': self.student_email,
            'reg_no': 'S123',
            'role': 'student',
            'password': self.password,
            'confirm_password': self.password,
        })
        self.assertEqual(response.status_code, 302)
        
        # Verify user and profile created
        user = CustomUser.objects.get(email=self.student_email)
        self.assertEqual(user.role, 'student')
        self.assertTrue(StudentProfile.objects.filter(user=user).exists())

        # Login as student
        response = self.client.post(reverse('login'), {
            'email': self.student_email,
            'password': self.password,
            'role': 'student',
        })
        self.assertRedirects(response, reverse('student_dashboard'))

    def test_faculty_signup_and_login(self):
        # Signup as faculty
        response = self.client.post(reverse('signup'), {
            'full_name': 'Test Faculty',
            'email': self.faculty_email,
            'reg_no': 'F123',
            'role': 'faculty',
            'password': self.password,
            'confirm_password': self.password,
        })
        self.assertEqual(response.status_code, 302)
        
        # Verify user and profile created
        user = CustomUser.objects.get(email=self.faculty_email)
        self.assertEqual(user.role, 'faculty')
        self.assertTrue(FacultyProfile.objects.filter(user=user).exists())

        # Login as faculty
        response = self.client.post(reverse('login'), {
            'email': self.faculty_email,
            'password': self.password,
            'role': 'faculty',
        })
        self.assertRedirects(response, reverse('faculty_dashboard'))

    def test_invalid_role_login(self):
        # Create a student user
        user = CustomUser.objects.create_user(username='S456', email='wrongrole@example.com', password=self.password)
        user.role = 'student'
        user.save()

        # Try to login as faculty
        response = self.client.post(reverse('login'), {
            'email': 'wrongrole@example.com',
            'password': self.password,
            'role': 'faculty',
        })
        # Should stay on login page with error
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid role selected for this account.')
