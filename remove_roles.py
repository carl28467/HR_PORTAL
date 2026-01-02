import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from apps.core.models import Role

ROLES_TO_REMOVE = [
    "Standard Employee",
    "Standard Employee VERIFY",
    "Supervisor",
    "Test Leave Role",
    "Test Role",
    "TestAdmin",
    "TestAdminRole",
    "TestEmployee",
    "TestEmpRole",
    "HR Executive",
    "HR Manager",
    "Employee Basic",
    "Employee Verify",
    "EmployeeRole",
]

def remove_roles():
    print("Starting role removal...")
    for role_name in ROLES_TO_REMOVE:
        try:
            role = Role.objects.get(name=role_name)
            if role.is_system_role:
                print(f"SKIPPING: {role_name} is a system role.")
            else:
                user_count = role.users.count()
                if user_count > 0:
                     print(f"WARNING: {role_name} has {user_count} users. Deleting anyway as requested.")
                
                role.delete()
                print(f"DELETED: {role_name}")
        except Role.DoesNotExist:
            print(f"NOT FOUND: {role_name}")
        except Exception as e:
            print(f"ERROR: Could not delete {role_name}: {e}")

    print("Role removal complete.")

if __name__ == "__main__":
    remove_roles()
