import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_tracker.settings')
django.setup()

from users.models import CustomUser

def create_admin():
    username = 'admin'
    email = 'college.admin13@gmail.com'
    password = 'college12#'
    
    # Check if user exists
    user = CustomUser.objects.filter(username=username).first()
    if user:
        user.email = email
        user.set_password(password)
        user.is_superuser = True
        user.is_staff = True
        user.role = 'admin'
        user.save()
        print(f"Superuser '{username}' updated successfully.")
    else:
        user = CustomUser.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        user.role = 'admin'
        user.save()
        print(f"Superuser '{username}' created successfully.")

if __name__ == '__main__':
    create_admin()
