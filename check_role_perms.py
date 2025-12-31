import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.core.models import Role, Permission
from django.contrib.auth import get_user_model

User = get_user_model()

def check_roles():
    print("Checking Role Permissions...")
    roles = Role.objects.all()
    for role in roles:
        perms = role.permissions.filter(module='Leaves')
        print(f"Role: {role.name}")
        if perms.exists():
            for p in perms:
                print(f"  - {p.codename}")
        else:
            print("  - No Leave permissions!")

    # Check a sample user
    # Assuming the user facing the issue is likely a standard employee or admin
    # Let's list users and their roles briefly
    print("\nUser Role Check (first 5):")
    for u in User.objects.all()[:5]:
        user_roles = u.roles.all()
        role_names = ", ".join([r.name for r in user_roles])
        print(f"User: {u.email}, Roles: {role_names}")
        if u.has_perm('leave.view_own'):
             print("  -> Has 'leave.view_own'")
        else:
             print("  -> MISSING 'leave.view_own'")

if __name__ == '__main__':
    check_roles()
