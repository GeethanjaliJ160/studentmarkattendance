import os
import django
import sys

# Setup django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_tracker.settings')
django.setup()

from users.models import CustomUser
from django.contrib.auth import authenticate

def fix_passwords():
    # Exclude admin to avoid locking the user out
    users = CustomUser.objects.exclude(role='admin')
    count = 0
    for u in users:
        u.set_password('college12#')
        u.save()
        count += 1
    print(f"Reset {count} passwords to 'college12#'")
    
    # Test one
    test_user = "FAC_BCA_1"
    auth = authenticate(username=test_user, password='college12#')
    print(f"Verification ({test_user}): {auth}")

if __name__ == "__main__":
    fix_passwords()
