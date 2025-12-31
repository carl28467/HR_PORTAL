import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.core.models import Role, Permission

User = get_user_model()

def verify_bridge():
    print("Verifying Permissions Bridge...")
    
    # 1. Setup Data
    email = 'bridge_test@example.com'
    User.objects.filter(email=email).delete()
    user = User.objects.create_user('bridge_test', email, 'password')
    
    role, _ = Role.objects.get_or_create(name='Test Leave Role')
    perm, _ = Permission.objects.get_or_create(codename='leave.view_own', defaults={'module': 'Leaves'})
    role.permissions.add(perm)
    
    user.roles.add(role)
    
    # 2. Check Standard Django Perm (via cache/backend)
    # Note: Model backend caching might interfere in a shell, but `has_perm` calls `has_app_permission` directly now.
    
    print(f"Checking 'leave.view_own' for user {user}...")
    
    if user.has_perm('leave.view_own'):
        print("✅ PASS: user.has_perm('leave.view_own') returned True.")
    else:
        print("❌ FAIL: user.has_perm('leave.view_own') returned False.")
        
    # Check a negative case
    if not user.has_perm('leave.approve_all_the_things'):
         print("✅ PASS: user.has_perm('random') returned False.")
    else:
        print("❌ FAIL: user.has_perm('random') returned True.")

    # Clean up
    User.objects.filter(email=email).delete()

if __name__ == '__main__':
    verify_bridge()
