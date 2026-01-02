import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from apps.core.models import Role
from apps.accounts.models import RoleHistory

def check_roles():
    with open('roles_report.txt', 'w') as f:
        f.write(f"{'Role Name':<30} | {'System':<10} | {'Users':<10} | {'History':<10}\n")
        f.write("-" * 70 + "\n")
        
        roles = Role.objects.all().order_by('name')
        for role in roles:
            user_count = role.users.count()
            history_count = RoleHistory.objects.filter(role=role).count()
            f.write(f"{role.name:<30} | {str(role.is_system_role):<10} | {user_count:<10} | {history_count:<10}\n")
        
    print("Report written to roles_report.txt")

if __name__ == "__main__":
    check_roles()
