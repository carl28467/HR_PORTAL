import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from apps.core.models import Role
from django.db.models import Count

def remove_employee_role():
    try:
        role = Role.objects.get(name='Employee')
        print(f"Found role: {role.name}")
        
        # Check usage
        user_count = role.users.count()
        print(f"Users assigned: {user_count}")
        
        if user_count > 0:
            print("WARNING: Users are assigned to this role. Listing first 5:")
            for user in role.users.all()[:5]:
                print(f"- {user.email}")
            
            confirm = input("Are you sure you want to delete this role? (yes/no): ")
            if confirm.lower() != 'yes':
                print("Aborting.")
                return

        # Force system role to False to allow deletion
        if role.is_system_role:
            print("Role is a system role. Setting is_system_role=False...")
            role.is_system_role = False
            role.save()
            
        role.delete()
        print("Role 'Employee' successfully deleted.")

    except Role.DoesNotExist:
        print("Role 'Employee' does not exist.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    remove_employee_role()
